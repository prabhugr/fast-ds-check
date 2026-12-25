#!/usr/bin/env python3
"""Check the rules snapshot against the official documents fetched for this run.

The rules snapshot is references/rules.md (the index, with the snapshot date) plus one
file per rule group in references/rules/. Every entry carries exact quotes from
official documents. This script looks for each quote in the text that
fetch_sources.py saved and checks whether recorded financial figures occur in
matched quotations. Legal interpretation and source locators need review. It also lists the lines on the official portal
pages that mention the scheme, and marks the ones the snapshot does not know about.

Usage:
    python3 verify_rules.py --sources DIR [--rules FILE_OR_FOLDER ...] [--only R1,R18.2] [--json]

Exit status:
    0  every quote matched and every checked financial figure appeared in a matched quote
    1  at least one rule needs reading in the official document
    2  usage error, or the rules file does not follow the expected format

The script reads local files only. It makes no network calls and writes no files.
"""

import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from difflib import SequenceMatcher

GROUP_RE = re.compile(r"^##\s+(R\d+)\.\s+(.*\S)\s*$")
RULE_RE = re.compile(r"^###\s+(R\d+\.\d+)\s+(.*\S)\s*$")
FIELD_RE = re.compile(r"^-\s+(Statement|Value|Note):\s*(.*\S)\s*$")
QUOTE_RE = re.compile(r'^-\s+Quote\s+\[(S\d+)\s*\|\s*([^\]]+?)\s*\]:\s*"(.*)"\s*$')
KNOWN_RE = re.compile(r'^-\s+Known\s+\[(S\d+)\]:\s*"(.*)"\s*$')
DATE_RE = re.compile(r"^Snapshot date:\s*(\d{4}-\d{2}-\d{2})")
TOKEN_RE = re.compile(r"\w+", re.UNICODE)
WATCH_RE = re.compile(r"fast\W{0,3}ds|(?<![a-z])fads(?![a-z])|foreign assets of small|disclosure scheme", re.I)
CHANGE_RE = re.compile(r"extend|extension|amend|corrigend|revis|supersed|substitut|withdraw", re.I)

WATCH_SOURCES = ("S1", "S2", "S12")   # portal home page, portal news, press release
MIN_WORDS, MAX_WORDS = 8, 70          # advised length of a quote
SHORTEST_QUOTE = 4                    # below this a quote proves too little to count
CLOSE_SCORE = 0.70                    # share of a quote's words found in order nearby
OLD_SNAPSHOT_DAYS = 30


# ---------------------------------------------------------------- text helpers

def nfkc(text):
    return unicodedata.normalize("NFKC", text)


def squash(text):
    """Letters and digits only, lower case.

    Two text extractors rarely agree on spaces, line breaks, hyphens or quotation
    marks. They do agree on the letters and digits, so quotes are compared on those.
    """
    return squash_marks(text)[0]


def squash_marks(text):
    """The squashed text, and for each of its characters whether it touched the one before it.

    A full stop between two digits is kept, so that 1.5 is not read as 15.
    """
    text = nfkc(text).lower()
    kept, glued, touching = [], [], False
    for i, ch in enumerate(text):
        if ch.isalnum() or (ch == "." and text[i - 1:i].isdigit() and text[i + 1:i + 2].isdigit()):
            kept.append(ch)
            # Keep number groups together at a quote boundary (1,234 is one figure).
            grouped = ch.isdigit() and i >= 2 and text[i - 1] == "," and text[i - 2].isdigit()
            glued.append(touching or grouped)
            touching = True
        else:
            touching = False
    return "".join(kept), glued


def found(needle, hay, glued):
    """Find normalized text without cutting into a word or number at either edge."""
    if not needle:
        return False
    at = hay.find(needle)
    while at >= 0:
        end = at + len(needle)
        cut_start = at > 0 and glued[at]
        cut_end = end < len(hay) and glued[end]
        if not cut_start and not cut_end:
            return True
        at = hay.find(needle, at + 1)
    return False


def india_today():
    return (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date()


def one_line(text, limit=320):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 3] + "..."


# ------------------------------------------------------------- the rules file

def parse_rules(path):
    """Read the snapshot. Returns (snapshot_date, rules, known_items, errors, warnings)."""
    snapshot_date, rules, known, errors, warnings = None, [], [], [], []
    seen, group, group_title, current = set(), None, None, None
    with open(path, encoding="utf-8-sig") as handle:
        lines = handle.read().splitlines()
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        match = DATE_RE.match(line)
        if match:
            snapshot_date = match.group(1)
            continue
        match = GROUP_RE.match(line)
        if match:
            group, group_title, current = match.group(1), match.group(2), None
            continue
        match = RULE_RE.match(line)
        if match:
            rule_id = match.group(1)
            if rule_id in seen:
                errors.append("line %d: %s appears twice" % (number, rule_id))
            seen.add(rule_id)
            if group is None or rule_id.split(".")[0] != group:
                errors.append("line %d: %s is not under its own '## %s.' heading"
                              % (number, rule_id, rule_id.split(".")[0]))
            current = {"id": rule_id, "group": rule_id.split(".")[0], "group_title": group_title,
                       "title": match.group(2), "statement": None, "values": [], "quotes": [],
                       "notes": [], "line": number}
            rules.append(current)
            continue
        if line.startswith("## ") or line.startswith("# "):
            group, group_title, current = None, None, None
            continue
        match = KNOWN_RE.match(line)
        if match:
            known.append({"source": match.group(1), "text": match.group(2)})
            continue
        if current is None or not line.startswith("- "):
            continue
        match = QUOTE_RE.match(line)
        if match:
            text = match.group(3).strip()
            words = len(text.split())
            if not squash(text):
                errors.append("line %d: %s has an empty quote" % (number, current["id"]))
            elif words < SHORTEST_QUOTE:
                errors.append("line %d: %s has a quote of %d words; a quote needs at least %d"
                              % (number, current["id"], words, SHORTEST_QUOTE))
            elif words < MIN_WORDS or words > MAX_WORDS:
                warnings.append("line %d: %s quote has %d words (advised %d to %d)"
                                % (number, current["id"], words, MIN_WORDS, MAX_WORDS))
            current["quotes"].append({"source": match.group(1), "locator": match.group(2), "text": text})
            continue
        match = FIELD_RE.match(line)
        if match:
            field, value = match.group(1), match.group(2)
            if "\u2014" in value:
                warnings.append("line %d: %s uses an em-dash outside a quote" % (number, current["id"]))
            if field == "Statement":
                if current["statement"]:
                    errors.append("line %d: %s has two Statement lines" % (number, current["id"]))
                current["statement"] = value
            elif field == "Value":
                if " = " not in value:
                    errors.append("line %d: %s Value line needs the form 'name = value'" % (number, current["id"]))
                else:
                    name, _, val = value.partition(" = ")
                    current["values"].append({"name": name.strip(), "value": val.strip()})
            else:
                current["notes"].append(value)
            continue
        errors.append("line %d: %s has a line the checker cannot read: %s" % (number, current["id"], one_line(line, 80)))
    for rule in rules:
        if not rule["statement"]:
            errors.append("%s has no Statement line" % rule["id"])
        if not rule["quotes"]:
            errors.append("%s has no Quote line" % rule["id"])
    return snapshot_date, rules, known, errors, warnings


def rule_files(paths):
    """Expand files and folders into the list of rules files to read, in a stable order."""
    files = []
    for path in paths:
        if os.path.isdir(path):
            names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md") and not name.startswith("."))
            files.extend(os.path.join(path, name) for name in names)
        else:
            files.append(path)
    return files


def parse_rule_set(paths):
    """Read several rules files as one snapshot. Entry ids must be unique across them."""
    snapshot_date, rules, known, errors, warnings, seen = None, [], [], [], [], {}
    for path in rule_files(paths):
        date, file_rules, file_known, file_errors, file_warnings = parse_rules(path)
        name = os.path.basename(path)
        snapshot_date = snapshot_date or date
        known.extend(file_known)
        errors.extend("%s: %s" % (name, problem) for problem in file_errors)
        warnings.extend("%s: %s" % (name, problem) for problem in file_warnings)
        for rule in file_rules:
            if rule["id"] in seen:
                errors.append("%s: %s also appears in %s" % (name, rule["id"], seen[rule["id"]]))
            seen[rule["id"]] = name
            rule["file"] = name
            rules.append(rule)
    rules.sort(key=lambda rule: [int(part) for part in rule["id"][1:].split(".")])
    return snapshot_date, rules, known, errors, warnings


def default_rule_paths(here):
    references = os.path.join(here, "..", "references")
    return [os.path.join(references, "rules.md"), os.path.join(references, "rules")]


def wanted(rule, only):
    if not only:
        return True
    return any(rule["id"] == item or rule["group"] == item for item in only)


# ------------------------------------------------------------ fetched sources

class Source(object):
    """One official document as fetch_sources.py left it on disk."""

    def __init__(self, source_id, folder, entry, have_manifest):
        self.id = source_id
        self.entry = entry or {}
        def named(key, default):
            # With a manifest, read only the files it names: a file left by an earlier run is not this run's text.
            name = self.entry.get(key) if have_manifest else default
            return os.path.join(folder, os.path.basename(name)) if isinstance(name, str) and name else None

        path, second_path = named("text_file", source_id + ".txt"), named("second_text_file", source_id + ".flow.txt")
        mode = self.entry.get("mode")
        if have_manifest and mode in (None, "failed", "manual"):
            path = None            # the manifest says this run did not get the document
        self.path = path if path and os.path.isfile(path) else None
        # A PDF can have a second text version that follows the reading order (see fetch_sources.py).
        self.second_path = second_path if self.path and second_path and os.path.isfile(second_path) else None
        self._text = self._squashed = self._tokens = self._index = None

    @property
    def available(self):
        return self.path is not None

    @property
    def basis(self):
        mode = self.entry.get("mode")
        if not self.available:
            return "not on disk"
        if mode == "live":
            fetched = self.entry.get("retrieved_at_utc")
            return "downloaded copy, fetched %s" % fetched if fetched else "downloaded copy, fetch date not recorded"
        if mode == "archive":
            stamp = self.entry.get("archive_timestamp") or ""
            day = "%s-%s-%s" % (stamp[:4], stamp[4:6], stamp[6:8]) if len(stamp) >= 8 else "date unknown"
            return "archived copy captured %s" % day
        if mode == "local":
            return "copy supplied by the person"
        return "file found, no manifest entry"

    @property
    def text(self):
        if self._text is None:
            parts = []
            for path in (self.path, self.second_path):
                if path:
                    with open(path, encoding="utf-8", errors="replace") as handle:
                        parts.append(nfkc(handle.read()))
            self._text = "\n\n".join(parts)
        return self._text

    @property
    def squashed(self):
        if self._squashed is None:
            self._squashed, self._glued = squash_marks(self.text)
        return self._squashed

    def nearest(self, quote):
        """Best passage that shares most of the quote's words in order, or None."""
        if self._tokens is None:
            self._tokens = [(m.group(0).lower(), m.start(), m.end()) for m in TOKEN_RE.finditer(self.text)]
            index = {}
            words = [t[0] for t in self._tokens]
            for position in range(len(words) - 2):
                index.setdefault((words[position], words[position + 1], words[position + 2]), []).append(position)
            self._index = index
        tokens = self._tokens
        wanted_words = [m.group(0).lower() for m in TOKEN_RE.finditer(nfkc(quote))]
        size = len(wanted_words)
        if size < 4:
            return None
        votes = {}
        for offset in range(size - 2):
            gram = (wanted_words[offset], wanted_words[offset + 1], wanted_words[offset + 2])
            for position in self._index.get(gram, ())[:50]:
                bucket = max(0, position - offset) // 8
                votes[bucket] = votes.get(bucket, 0) + 1
        best = None
        for bucket, _count in sorted(votes.items(), key=lambda item: -item[1])[:4]:
            low = max(0, bucket * 8 - 8)
            high = min(len(tokens), bucket * 8 + size + 16)
            window = [t[0] for t in tokens[low:high]]
            blocks = [b for b in SequenceMatcher(None, wanted_words, window, autojunk=False).get_matching_blocks() if b.size]
            if not blocks:
                continue
            score = sum(b.size for b in blocks) / float(size)
            if best is None or score > best[0]:
                first = low + blocks[0].b
                last = low + blocks[-1].b + blocks[-1].size - 1
                best = (score, one_line(self.text[tokens[first][1]:tokens[last][2]]))
        return best


def load_sources(folder):
    manifest, run_at, have_manifest, unreadable_manifest = {}, None, False, False
    path = os.path.join(folder, "manifest.json")
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
            manifest = dict((entry["id"], entry) for entry in data.get("sources", [])
                            if isinstance(entry, dict) and "id" in entry)
            run_at, have_manifest = data.get("run_at_utc"), True
        except (ValueError, OSError, TypeError, AttributeError):
            manifest, unreadable_manifest = {}, True
    cache = {}

    def get(source_id):
        if source_id not in cache:
            cache[source_id] = Source(source_id, folder, manifest.get(source_id), have_manifest)
        return cache[source_id]

    return get, run_at, have_manifest, unreadable_manifest


# ------------------------------------------------------------------ checking

def check_quote(quote, source):
    if not source.available:
        if source.entry.get("file") and source.entry.get("mode") in ("live", "archive", "local"):
            return {"status": "NO TEXT VERSION"}
        return {"status": "SOURCE MISSING"}
    if found(squash(quote["text"]), source.squashed, source._glued):
        return {"status": "CONFIRMED", "basis": source.basis}
    near = source.nearest(quote["text"])
    if near and near[0] >= CLOSE_SCORE:
        return {"status": "CLOSE", "basis": source.basis, "score": round(near[0], 2), "passage": near[1]}
    return {"status": "NOT FOUND", "basis": source.basis}


# Report numeric presence only. A passage can contain several rates or amounts;
# deciding which one applies still requires reading the passage and its context.
NUMBER_WORDS = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(),
    range(20)))
NUMBER_WORDS.update(dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10))))
SCALES = {"hundred": 100, "thousand": 1000, "lakh": 100000, "million": 1000000,
          "crore": 10000000, "billion": 1000000000}
DIGITS = r"\d+(?:,\d+)*(?:\.\d+)?"
FIGURE_RE = re.compile(r"(?<!\w)(?<!\d\.)(?P<number>" + DIGITS + "|nil|" + "|".join(NUMBER_WORDS)
                       + r")(?!\w)(?:\s+(?P<scale>" + "|".join(SCALES) + r")(?:s)?\b)?", re.I)
PERCENT_RE = re.compile(r"\s*(?:%|per\s*cent\b)", re.I)
FINANCIAL_NAME_RE = re.compile(r"(?:^|_)(?:fee|penalty|limit|threshold|fine|rate|fmv|inr|usd)(?:_|$)")
CURRENCY_AMOUNT_BEFORE = re.compile(r"(?:₹|\bRs\.?|\bINR|\$|\bUSD)\s*$", re.I)
CURRENCY_AMOUNT_AFTER = re.compile(r"\s*(?:rupees?|USD|US dollars?|United States dollars?)\b", re.I)


def quoted_figures(text):
    """Yield numeric magnitudes, percentage markers and figures printed as money."""
    text = nfkc(text).lower()
    for match in FIGURE_RE.finditer(text):
        raw = match["number"].replace(",", "")
        if raw == "nil":
            number = Decimal(0)
        elif raw.isalpha():
            number = Decimal(NUMBER_WORDS[raw])
        else:
            number = Decimal(raw)
        percent = bool(PERCENT_RE.match(text, match.end()))
        money = (raw == "nil" or CURRENCY_AMOUNT_BEFORE.search(text[:match.start()])
                 or CURRENCY_AMOUNT_AFTER.match(text, match.end()))
        yield number * SCALES.get(match["scale"], 1), "percent" if percent else "number"
        if money and not percent:
            yield number * SCALES.get(match["scale"], 1), "money"


def financial_value(value):
    """Identify the snapshot's decimal amounts, percentages and exchange rates."""
    raw = value["value"]
    number = re.match(r"^(\d+(?:\.\d+)?)(?=\s|$)", raw)
    if not number:
        return None
    unit = raw[number.end():].strip().lower()
    percent = unit.startswith(("percent", "per cent", "%"))
    currency = any(marker in unit for marker in ("₹", "rupee", "rs.", "$", "usd", "(nil)"))
    if percent:
        return Decimal(number.group(1)), "percent"
    if currency:
        return Decimal(number.group(1)), "money"
    if not unit and FINANCIAL_NAME_RE.search(value["name"]):
        key = value["name"].split("_")
        unit_type = "money" if {"fee", "penalty", "limit", "threshold", "fine", "fmv"}.intersection(key) else "number"
        return Decimal(number.group(1)), unit_type
    return None


def check_rule(rule, get_source):
    results = []
    for quote in rule["quotes"]:
        outcome = check_quote(quote, get_source(quote["source"]))
        outcome.update({"source": quote["source"], "locator": quote["locator"], "text": quote["text"]})
        results.append(outcome)
    states = [r["status"] for r in results]
    if not states:
        status = "NOT CHECKED"
    elif all(s == "CONFIRMED" for s in states):
        status = "CONFIRMED"
    elif any(s in ("CLOSE", "NOT FOUND", "NO TEXT VERSION") for s in states):
        status = "READ THE SOURCE"
    elif any(s == "CONFIRMED" for s in states):
        status = "PARTLY CONFIRMED"
    else:
        status = "NOT CHECKED"
    supported, manual, withheld = [], [], []
    matched = [q for q in results if q["status"] == "CONFIRMED"]
    figures = {figure for q in matched for figure in quoted_figures(q["text"])}
    for value in rule["values"]:
        figure = financial_value(value)
        if figure is None:
            manual.append(value)
        elif figure in figures:
            supported.append(value)
        else:
            withheld.append(value["name"])
    if withheld and matched:
        status = "READ THE SOURCE"
    basis = []
    for r in results:
        if r["status"] == "CONFIRMED":
            label = "%s %s" % (r["source"], r["basis"])
            if label not in basis:
                basis.append(label)
    return {"id": rule["id"], "title": rule["title"], "group": rule["group"], "file": rule.get("file"),
            "statement": rule["statement"],
            "values": supported, "values_requiring_review": manual, "withheld_values": withheld,
            "notes": rule["notes"], "status": status, "basis": basis, "quotes": results}


NEWS_DATE_RE = re.compile(r"^\s*(\d{1,2})-([A-Za-z]{3})-(\d{4})\s*$")
MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
          "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}


def news_date(line):
    """The date on a line that holds only a date such as 16-Dec-2026, or None."""
    match = NEWS_DATE_RE.match(line)
    if not match or match.group(2).lower() not in MONTHS:
        return None
    try:
        return datetime(int(match.group(3)), MONTHS[match.group(2).lower()], int(match.group(1))).date()
    except ValueError:
        return None


def news_watch(get_source, known, snapshot_date=None):
    """Lines on the official pages that mention the scheme, and news items dated since the snapshot.

    KNOWN  the line holds a text the snapshot lists, and does not speak of a change
    NEW    the line mentions the scheme and the snapshot does not list it
    LATER  a dated news item from the snapshot date onwards that does not name the scheme;
           a notification can change a date or an amount without naming it
    """
    since = None
    if snapshot_date:
        try:
            since = datetime.strptime(snapshot_date, "%Y-%m-%d").date()
        except ValueError:
            since = None
    seen, items = set(), []
    for source_id in WATCH_SOURCES:
        source = get_source(source_id)
        if not source.available:
            items.append({"source": source_id, "status": "NOT READ", "line": "this page is not on disk"})
            continue
        items.append({"source": source_id, "status": "SOURCE", "line": source.basis})
        pages = source.entry.get("pages_expected")
        if pages and source.entry.get("pages_read", 0) < pages:
            items.append({"source": source_id, "status": "PARTIAL",
                          "line": "%s of %s news pages read. Check the missing pages for later notices."
                                  % (source.entry.get("pages_read", 0), pages)})
        dated = None                      # the date printed on the line before a news item
        for line in source.text.splitlines():
            found_date = news_date(line)
            if found_date:
                dated = found_date
                continue
            key = squash(line)
            if not key:
                continue
            item_date, dated = dated, None
            hits = [item["text"] for item in known if squash(item["text"]) and squash(item["text"]) in key]
            if WATCH_RE.search(line) or hits:
                if key in seen:
                    continue
                seen.add(key)
                # A line that speaks of a change is new unless the snapshot's own words speak of it too.
                changed = CHANGE_RE.search(line) and not any(CHANGE_RE.search(text) for text in hits)
                status = "KNOWN" if hits and not changed else "NEW"
                items.append({"source": source_id, "status": status, "line": one_line(line)})
            elif since and item_date and item_date >= since and key not in seen:
                seen.add(key)
                items.append({"source": source_id, "status": "LATER",
                              "line": "%s  %s" % (item_date.isoformat(), one_line(line, 260))})
    return items


# -------------------------------------------------------------------- output

CHECK_SCOPE = ("A match checks quotation text and the presence of a supported financial figure. "
               "Read the cited passage to verify its location, interpretation, units and applicability. "
               "This checker reads saved files. Confirm current guidance with the publisher.")

LEGEND = """What each result means
  CONFIRMED         All quoted passages matched the saved text. Any checked financial figure
                    appears in a matched passage. Review its meaning and all other inputs.
  PARTLY CONFIRMED  At least one quote was found, and another quote's document is not on disk.
                    Identify which evidence is still missing before using a conclusion.
  READ THE SOURCE   A passage or financial figure could not be matched. Read the official
                    source and resolve the difference before using it in a calculation.
  NOT CHECKED       None of the rule's documents are on disk. Fetch them, or label the rule
                    'snapshot only' with the snapshot date and lower your confidence.
  NO TEXT VERSION   (on a quote line) The document is on disk as a PDF, and no text version
                    could be made. Install pdftotext (Poppler) or the pypdf package and fetch
                    again, or open the PDF and read the passage.
News watch
  NEW items are lines on the official pages that mention the scheme and that the snapshot
  does not list. Read each one before you rely on any date, amount or limit.
  LATER items are news lines dated on or after the snapshot date that do not name the scheme.
  Read their titles, because a notification can change a date or an amount without naming it."""


def status_words(quote, snapshot_date):
    """The status of one quote in the words the report uses."""
    state, basis = quote["status"], quote.get("basis") or ""
    dated = "snapshot dated %s" % snapshot_date if snapshot_date else "snapshot date not stated"
    if state == "CONFIRMED":
        if basis.startswith("downloaded copy"):
            return "matched in " + basis
        if basis.startswith("archived copy"):
            return "confirmed in archived copy," + basis[len("archived copy"):]
        if basis.startswith("copy supplied"):
            return "confirmed in a copy the person supplied"
        return "confirmed (%s)" % basis
    if state in ("CLOSE", "NOT FOUND"):
        return "read the source: these words were not found word for word"
    if state == "NO TEXT VERSION":
        return "snapshot only, %s (the PDF has no text version)" % dated
    return "snapshot only, %s (document not read in this run)" % dated


def cell(text):
    """Text made safe for one cell of a markdown table."""
    return " ".join(str(text or "").split()).replace("|", "\\|")


def print_table(report):
    """Rows for the 'Rules applied' table of the report: one row for each quote of each chosen rule."""
    out = ["| Rule | Snapshot summary for review | Quoted words | Source and stated locator | Quote check |",
           "|---|---|---|---|---|"]
    counts = {}
    for rule in report["rules"]:
        first = True
        for quote in rule["quotes"]:
            words = status_words(quote, report["snapshot_date"])
            key = words.split(",")[0].split(":")[0].split(" (")[0]
            counts[key] = counts.get(key, 0) + 1
            out.append("| %s | %s | \"%s\" | %s; %s | %s |" % (
                cell("%s %s" % (rule["id"], rule["title"])) if first else "",
                cell(rule["statement"]) if first and not rule["withheld_values"] else "",
                cell(quote["text"]), quote["source"], cell(quote["locator"]), cell(words)))
            first = False
    out.append("")
    out.append(CHECK_SCOPE)
    for rule in report["rules"]:
        if rule["withheld_values"]:
            out.append("%s: withheld figures requiring source review: %s." % (
                rule["id"], ", ".join(rule["withheld_values"])))
    out.append("Rules: %d. Quotes: %s." % (len(report["rules"]),
               ", ".join("%d %s" % (number, key) for key, number in sorted(counts.items())) or "none"))
    if report["errors"]:
        out.append("The rules files have format errors. Run the check without --table to see them.")
    print("\n".join(out))


def print_entries(report):
    """The chosen entries in full, as the group files hold them, with the status of each quote."""
    out = [CHECK_SCOPE, ""]
    for rule in report["rules"]:
        out.append("### %s %s   [%s]" % (rule["id"], rule["title"], rule["status"]))
        out.append("- Snapshot summary for review: %s" % rule["statement"])
        for value in rule["values"]:
            out.append("- Figure present in a matched quote: %s = %s" % (value["name"], value["value"]))
        for value in rule["values_requiring_review"]:
            out.append("- Snapshot value for manual review: %s = %s" % (value["name"], value["value"]))
        if rule["withheld_values"]:
            out.append("- Withheld until checked in the source: %s" % ", ".join(rule["withheld_values"]))
        for quote in rule["quotes"]:
            out.append("- Quote [%s | %s]: \"%s\"" % (quote["source"], quote["locator"], quote["text"]))
            out.append("    status: %s" % status_words(quote, report["snapshot_date"]))
        for note in rule["notes"]:
            out.append("- Note: %s" % note)
        out.append("")
    if report["errors"]:
        out.append("The rules files have format errors. Run the check without --show to see them.")
    print("\n".join(out))


def print_report(report, show_warnings=False):
    out = []
    out.append("FAST-DS rules check")
    out.append(CHECK_SCOPE)
    age = report["snapshot_age_days"]
    out.append("Snapshot date : %s%s" % (report["snapshot_date"] or "not stated in the rules file",
                                        "  (%d days before today)" % age if age is not None else ""))
    out.append("Today in India: %s" % report["today_india"])
    out.append("Sources       : %s%s" % (report["sources_folder"],
                                        "  (fetched %s)" % report["sources_run_at_utc"] if report["sources_run_at_utc"] else ""))
    if not report["have_manifest"]:
        out.append("                no manifest.json found here, so the way each document was obtained is unknown")
    if report["sources_age_days"] is not None and report["sources_age_days"] > 1:
        out.append("                the oldest of these documents was fetched %d days ago. Fetch it again to check current wording."
                   % report["sources_age_days"])
    if age is not None and age > OLD_SNAPSHOT_DAYS:
        out.append("The snapshot is more than %d days old. Treat any rule that is not confirmed as out of date." % OLD_SNAPSHOT_DAYS)
    out.append("")
    width = max([len(r["id"]) for r in report["rules"]] + [5])
    for rule in report["rules"]:
        basis = "  [%s]" % "; ".join(rule["basis"]) if rule["basis"] else ""
        out.append("%-*s  %-16s  %s%s" % (width, rule["id"], rule["status"], rule["title"], basis))
        if rule["withheld_values"]:
            out.append("  Withheld until checked in the source: %s" % ", ".join(rule["withheld_values"]))
        for quote in rule["quotes"]:
            if quote["status"] == "CONFIRMED":
                continue
            out.append("%s  - %s [%s | %s]: \"%s\"" % (" " * width, quote["status"], quote["source"],
                                                      quote["locator"], one_line(quote["text"], 160)))
            if quote["status"] == "CLOSE":
                out.append("%s    nearest passage (%.0f%% of the words): \"%s\"" % (" " * width, quote["score"] * 100, quote["passage"]))
    out.append("")
    summary = report["summary"]
    out.append("Rules checked: %d   confirmed: %d   partly confirmed: %d   read the source: %d   not checked: %d"
               % (summary["rules"], summary["CONFIRMED"], summary["PARTLY CONFIRMED"],
                  summary["READ THE SOURCE"], summary["NOT CHECKED"]))
    if report["news"]:
        out.append("")
        out.append("News watch (lines on the official pages that mention the scheme)")
        for item in report["news"]:
            out.append("  %-8s %-3s %s" % (item["status"], item["source"], item["line"]))
    for label, problems in (("Format errors in the rules file", report["errors"]),
                            ("Format warnings", report["warnings"] if show_warnings else [])):
        if problems:
            out.append("")
            out.append(label)
            out.extend("  " + problem for problem in problems)
    out.append("")
    out.append(LEGEND)
    print("\n".join(out))


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    here = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser(
        description="Check each quote in the rules snapshot against the official documents fetched for this run.",
        epilog="Exit status: 0 when all quotations and checked financial figures match; 1 when a source needs review "
               "(read the lines printed for it); 2 when the check could not run or the rules files have a format error.")
    parser.add_argument("--sources", required=True, help="folder written by fetch_sources.py (holds manifest.json and the S*.txt files)")
    parser.add_argument("--rules", nargs="+", default=None, metavar="FILE_OR_FOLDER",
                        help="rules files or folders to check (default: references/rules.md and every file in references/rules/)")
    parser.add_argument("--only", default="", help="comma-separated rule ids to check, for example R1,R18 or R7.2")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("--table", action="store_true",
                        help="print markdown rows for the report's 'Rules applied' table: exact words, source, locator "
                             "and status for each quote of the rules chosen with --only")
    parser.add_argument("--show", action="store_true",
                        help="print the entries chosen with --only in full (statement, values, quotes, notes), "
                             "with the status of each quote")
    parser.add_argument("--lint", action="store_true",
                        help="also print advisory format warnings, for people who edit the rules files")
    args = parser.parse_args(argv)

    rule_paths = args.rules or default_rule_paths(here)
    missing = [path for path in rule_paths if not os.path.exists(path)]
    if missing:
        print("Rules not found: %s" % ", ".join(missing), file=sys.stderr)
        return 2
    if not os.path.isdir(args.sources):
        print("Sources folder not found: %s. Run fetch_sources.py first." % args.sources, file=sys.stderr)
        return 2

    snapshot_date, rules, known, errors, warnings = parse_rule_set(rule_paths)
    only = [item.strip() for item in args.only.split(",") if item.strip()]
    known_ids = {rule["id"] for rule in rules} | {rule["group"] for rule in rules}
    unknown = sorted(set(only) - known_ids)
    if unknown:
        problem = "Unknown rule or group in --only: %s" % ", ".join(unknown)
        errors.append(problem)
        print(problem, file=sys.stderr)
    rules = [rule for rule in rules if wanted(rule, only)]
    get_source, run_at, have_manifest, unreadable_manifest = load_sources(args.sources)
    if unreadable_manifest:
        print("manifest.json in %s cannot be read. Run fetch_sources.py again." % args.sources, file=sys.stderr)
        return 2
    checked = [check_rule(rule, get_source) for rule in rules]

    today = india_today()
    age = None
    if snapshot_date:
        try:
            age = (today - datetime.strptime(snapshot_date, "%Y-%m-%d").date()).days
        except ValueError:
            errors.append("Snapshot date is not a valid date: %s" % snapshot_date)
    sources_age = None
    # The oldest fetch among the documents these rules quote. A later run for one document
    # renews the manifest's own date and leaves the other documents as old as they were.
    fetch_days = [run_at] if isinstance(run_at, str) else []
    for source_id in sorted({quote["source"] for rule in rules for quote in rule["quotes"]}):
        source = get_source(source_id)
        fetched = source.entry.get("retrieved_at_utc")
        if source.available and source.entry.get("mode") in ("live", "archive") and isinstance(fetched, str):
            fetch_days.append(fetched)
    for stamp in fetch_days:
        if not re.match(r"^\d{4}-\d{2}-\d{2}", stamp):
            continue
        try:
            days = (datetime.now(timezone.utc).date() - datetime.strptime(stamp[:10], "%Y-%m-%d").date()).days
        except ValueError:
            continue
        sources_age = days if sources_age is None else max(sources_age, days)
    summary = {"rules": len(checked)}
    for status in ("CONFIRMED", "PARTLY CONFIRMED", "READ THE SOURCE", "NOT CHECKED"):
        summary[status] = sum(1 for rule in checked if rule["status"] == status)
    report = {"snapshot_date": snapshot_date, "snapshot_age_days": age, "today_india": today.isoformat(),
              "sources_folder": args.sources, "sources_run_at_utc": run_at, "sources_age_days": sources_age,
              "have_manifest": have_manifest, "check_scope": CHECK_SCOPE,
              "rules": checked, "summary": summary, "news": news_watch(get_source, known, snapshot_date),
              "errors": errors, "warnings": warnings}

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    elif args.table:
        print_table(report)
    elif args.show:
        print_entries(report)
    else:
        print_report(report, show_warnings=args.lint)
    if errors or not checked:
        if not checked and not errors:
            print("No rules matched. Check the --rules paths and the --only list.", file=sys.stderr)
        return 2
    return 0 if summary["CONFIRMED"] == len(checked) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, UnicodeError, ValueError) as error:
        print("verify_rules.py could not finish: %s" % error, file=sys.stderr)
        sys.exit(2)
