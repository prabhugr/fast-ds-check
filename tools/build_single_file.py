#!/usr/bin/env python3
"""Build the single-file edition of the fast-ds-check skill.

Some assistants take one uploaded file and have no skills folder. This script joins
SKILL.md, the reference files and the list of official addresses into
single-file/fast-ds-check.md, so that such an assistant gets the same guide.

    python3 tools/build_single_file.py           write the file
    python3 tools/build_single_file.py --check   exit 1 if the file is out of date

Run it after changing any file in skills/fast-ds-check/. Standard library only.
"""

import argparse
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "fast-ds-check")
OUT = os.path.join(ROOT, "single-file", "fast-ds-check.md")

# Order matters: the method first, then the source notes, then the rules, which are long.
PARTS_BEFORE_RULES = [
    "references/questionnaire.md",
    "references/decision-flow.md",
    "references/report-template.md",
    "references/documents.md",
]
PARTS_AFTER_RULES = [
    "references/official-sources.md",
    "references/rule-map.md",
]
PARTS = PARTS_BEFORE_RULES + ["references/rules.md"] + PARTS_AFTER_RULES
RULES_FOLDER = "references/rules"
RULES_INDEX_CUT = "## Entry format"     # the single file keeps the index up to this heading

HEADER = """# FAST-DS Check

Use this guide to check whether your filed Indian returns account for your foreign holdings and income and whether a disclosure under FAST-DS may be relevant. The result shows what was checked, any gaps found by year and the rules behind your filing options.

**How to use it.** Attach the guide to your assistant and ask, “Could FAST-DS apply to me? Help me check my returns.” Start with what you remember. A hosted assistant processes what you paste or attach under its provider’s terms. If a record is needed, share just the relevant pages or entries with your PAN, account numbers and other identifiers redacted. Keep passwords and one-time codes out of the chat.

**Screening.** Check the person's message against the questions in `references/questionnaire.md`. Give the short NO GAP FOUND answer when every material screening point has been answered and supports it.

**Notes for the assistant.**

- The guide names files such as `references/decision-flow.md`. Each one is a part of this document, under a heading that begins with "PART:". The guide itself, SKILL.md, comes first.
- The helper scripts are not included here. Where the guide names a script, follow the rows of "Work with what you have" for an assistant that cannot run scripts, and do any arithmetic step by step with the working shown.
- With no file system, skip the working folder, and give the full report in the chat after the summary when the person asks for it.
- The rules are in the part "core rule entries". It holds the entries that most cases turn on, each with its statement, values, notes and the quotes that carry its operative words. In this file an entry starts with its id in bold, for example `**R7.2`, so search for that in place of the `### R7.2` heading the guide mentions. The part `references/rules.md` lists the rule groups and names these core entries.
- The repository holds every entry and every quote under `skills/fast-ds-check/references/rules/`. When a case needs a rule that is not among the core entries, say so, and read the rule in the official document that the rule map names, or ask the person for that group file.
- The official addresses are in the part named `references/official-sources.json`.
"""

FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.S)
CORE_RE = re.compile(r"^-\s+Core:\s*(.*\S)\s*$", re.M)
ENTRY_RE = re.compile(r"\bR[1-9]\d*\.\d+\b")


def load_parser():
    """The rules parser lives in the skill's own check script. Reuse it so both read one format."""
    path = os.path.join(SKILL, "scripts", "verify_rules.py")
    spec = importlib.util.spec_from_file_location("fds_verify_rules_for_bundle", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(relative):
    with open(os.path.join(SKILL, relative), encoding="utf-8") as handle:
        return handle.read().strip() + "\n"


def addresses_table():
    with open(os.path.join(SKILL, "references", "official-sources.json"), encoding="utf-8") as handle:
        registry = json.load(handle)
    lines = ["Registry reviewed on %s. Core sources are the ones the check cannot do without." % registry.get("registry_reviewed_on", "an unstated date"),
             "", "| Id | Core | Document | Official address | Note |", "|---|---|---|---|---|"]
    for source in registry["sources"]:
        note = source.get("fetch_note") or source.get("discover") or ""
        cells = [source["id"], "yes" if source.get("core") else "no", source["title"], source.get("url") or "", note]
        lines.append("| " + " | ".join(cell.replace("|", "/").replace("\n", " ") for cell in cells) + " |")
    return "\n".join(lines) + "\n"


def rule_group_files():
    folder = os.path.join(SKILL, RULES_FOLDER)
    names = sorted(name for name in os.listdir(folder) if name.endswith(".md")) if os.path.isdir(folder) else []
    return ["%s/%s" % (RULES_FOLDER, name) for name in names]


def part(name, text):
    return "\n---\n\n# PART: %s\n\n%s" % (name, text)


def build():
    skill_text = FRONTMATTER_RE.sub("", read("SKILL.md"), count=1).lstrip()
    chunks = [HEADER, part("SKILL.md", skill_text)]
    for relative in PARTS_BEFORE_RULES:
        chunks.append(part(relative, read(relative)))
    parser = load_parser()
    index = read("references/rules.md")
    core = set()
    for line in CORE_RE.findall(index):
        core.update(item.strip() for item in line.split(",") if item.strip())
    # Keep entries the method tells an offline assistant to use, including explicit ranges.
    method = "\n".join([skill_text] + [read(relative) for relative in PARTS_BEFORE_RULES])
    core.update(ENTRY_RE.findall(method))
    for group, start, end in re.findall(r"\bR(\d+)\.(\d+)\s+to\s+R\1\.(\d+)\b", method):
        core.update("R%s.%d" % (group, n) for n in range(int(start), int(end) + 1))
    groups = [compact_group(parser, relative, core) for relative in rule_group_files()]
    total = sum(count for _text, count in groups)
    overview = index.split(RULES_INDEX_CUT, 1)[0].rstrip() + "\n"
    overview += "\nThe repository holds %d entries in all. The core entries follow in the next part.\n" % total
    chunks.append(part("references/rules.md", overview))
    chunks.append(part("core rule entries", "".join(text for text, _count in groups)))
    for relative in PARTS_AFTER_RULES:
        chunks.append(part(relative, read(relative)))
    chunks.append(part("references/official-sources.json", addresses_table()))
    return "".join(chunks)


def compact_group(parser, relative, core):
    """The core entries of one rule group, as text, and the number of entries in the whole group."""
    _date, rules, _known, errors, _warnings = parser.parse_rules(os.path.join(SKILL, relative))
    if errors:
        raise SystemExit("Cannot build: %s has format errors: %s" % (relative, "; ".join(errors)))
    if not rules:
        raise SystemExit("Cannot build: %s has no entries" % relative)
    chosen = [rule for rule in rules if rule["id"] in core]
    if not chosen:
        return "", len(rules)
    lines = ["## %s. %s" % (rules[0]["group"], rules[0]["group_title"]), ""]
    for rule in chosen:
        text = "**%s %s.** %s" % (rule["id"], rule["title"].rstrip("."), rule["statement"])
        if rule["values"]:
            text += " Values: " + "; ".join("%s = %s" % (v["name"], v["value"]) for v in rule["values"]) + "."
        for note in rule["notes"]:
            text += " Note: " + note
        lines.append(text)
        for quote in rule["quotes"]:
            lines.append('> "%s" [%s | %s]' % (quote["text"], quote["source"], quote["locator"]))
        lines.append("")
    return "\n".join(lines) + "\n", len(rules)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build single-file/fast-ds-check.md from the skill folder.")
    parser.add_argument("--check", action="store_true", help="do not write; exit 1 if the file on disk is out of date")
    args = parser.parse_args(argv)
    missing = [p for p in ["SKILL.md"] + PARTS if not os.path.isfile(os.path.join(SKILL, p))]
    if not rule_group_files():
        missing.append(RULES_FOLDER + "/R*.md")
    if missing:
        print("Cannot build: missing %s" % ", ".join(missing), file=sys.stderr)
        return 2
    text = build()
    if args.check:
        current = None
        if os.path.isfile(OUT):
            with open(OUT, encoding="utf-8") as handle:
                current = handle.read()
        if current != text:
            print("single-file/fast-ds-check.md is out of date. Run: python3 tools/build_single_file.py", file=sys.stderr)
            return 1
        print("single-file/fast-ds-check.md is up to date.")
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("Wrote %s (%d lines)" % (os.path.relpath(OUT, ROOT), text.count("\n")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
