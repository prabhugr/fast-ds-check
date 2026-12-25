#!/usr/bin/env python3
"""Fetch the official FAST-DS sources listed in references/official-sources.json.

The skill carries a dated snapshot of the rules. This script puts the official
documents on disk, so that verify_rules.py can check the snapshot against them.

For each source it tries, in order:
  1. the live official URL, and a second official address where the registry
     gives one;
  2. an archived copy of that same URL from the Internet Archive, when the live
     site refuses automated downloads or cannot be reached;
  3. nothing. The source is reported as unavailable, and the person running the
     skill is asked to download it in a browser and pass it with --local.

One source is a search form on an official site. The script submits the form
with the fields the registry names and keeps the answer.

It writes each document, a plain-text version where it can make one, and a
manifest.json that records where every file came from and when.

Usage (run it from the folder the person works in, with the script's full path):
  python3 fetch_sources.py --out fast-ds-check-work/sources
  python3 fetch_sources.py --out fast-ds-check-work/sources --only S3,S6,S7
  python3 fetch_sources.py --out fast-ds-check-work/sources --local S6=/path/to/FAST-DS-FAQs.pdf
  python3 fetch_sources.py --list

Only the Python standard library is needed. Certificate checking is never
switched off. Nothing about the person is sent anywhere: the only requests are
downloads of public documents and one public search form.
"""

import argparse
import gzip
import hashlib
import html as html_lib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

USER_AGENT = "fast-ds-check/1.0 (official-document fetcher)"
ARCHIVE_API = "https://archive.org/wayback/available?url="
INDIACODE_SEARCH = "https://indiacode.gov.in/server/api/discover/search/objects?query=%s&dsoType=ITEM&size=100&page=%d"
INDIACODE_HANDLE = "https://indiacode.gov.in/handle/%s"
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(HERE, "..", "references", "official-sources.json")


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class _TextExtractor(HTMLParser):
    """Turn an HTML page into readable text, dropping scripts and styles."""

    SKIP = {"script", "style", "noscript", "svg", "head"}
    BLOCK = {"p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5", "h6", "table", "section", "td", "th"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self._skip_depth = 0
        elif tag in self.SKIP:
            self._skip_depth += 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._skip_depth:
            self.parts.append(data)

    def text(self):
        raw = "".join(self.parts)
        raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
        raw = re.sub(r"\n\s*\n+", "\n", raw)
        return raw.strip() + "\n"


def html_to_text(markup):
    extractor = _TextExtractor()
    extractor.feed(markup)
    extractor.close()
    return extractor.text()


OFFICIAL_HOSTS = ("incometax.gov.in", "incometaxindia.gov.in", "sansad.in", "egazette.gov.in", "indiacode.gov.in",
                  "pib.gov.in", "indiabudget.gov.in", "rbi.org.in", "archive.org")
MAX_BYTES = 60 * 1024 * 1024


def allowed(url):
    parts = urllib.parse.urlsplit(url)
    host = (parts.hostname or "").lower()
    return parts.scheme == "https" and any(host == name or host.endswith("." + name) for name in OFFICIAL_HOSTS)


class _OfficialOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise urllib.error.HTTPError(newurl, code, "redirect away from the official hosts refused", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(_OfficialOnly)


def http_get(url, timeout):
    """Return (status, final_url, content_type, body). Raises on any failure."""
    if not allowed(url):
        raise ValueError("not an https address on an official host: %s" % url)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with OPENER.open(request, timeout=timeout) as response:
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("answer larger than %d bytes" % MAX_BYTES)
        return response.status, response.geturl(), response.headers.get("Content-Type", ""), unpacked(body)


def hidden_fields(markup):
    """The hidden inputs of a web form, as a dict. A search form on an official site needs them sent back."""
    fields = {}
    for tag in re.findall(r"<input\b[^>]*>", markup, flags=re.I):
        if not re.search(r"""type\s*=\s*["']hidden["']""", tag, flags=re.I):
            continue
        name = re.search(r"""name\s*=\s*["']([^"']*)["']""", tag, flags=re.I)
        value = re.search(r"""value\s*=\s*["']([^"']*)["']""", tag, flags=re.I)
        if name:
            fields[name.group(1)] = html_lib.unescape(value.group(1)) if value else ""
    return fields


def http_form(url, fields, timeout):
    """Open a search form on an official site and submit it. Return (status, final_url, body).

    The page is read first, because the site expects its own hidden fields and cookie to come back
    with the query. Nothing but the fields named in the registry is added.
    """
    if not allowed(url):
        raise ValueError("not an https address on an official host: %s" % url)
    opener = urllib.request.build_opener(_OfficialOnly, urllib.request.HTTPCookieProcessor())
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    with opener.open(urllib.request.Request(url, headers=headers), timeout=timeout) as response:
        page = unpacked(response.read(MAX_BYTES + 1)).decode("utf-8", "replace")
    data = hidden_fields(page)
    data.update(fields)
    headers.update({"Referer": url, "Content-Type": "application/x-www-form-urlencoded"})
    request = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode("utf-8"), headers=headers)
    with opener.open(request, timeout=timeout) as response:
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("answer larger than %d bytes" % MAX_BYTES)
        return response.status, response.geturl(), unpacked(body)


def describe_error(error):
    if isinstance(error, urllib.error.HTTPError):
        return "HTTP %s %s" % (error.code, error.reason)
    if isinstance(error, urllib.error.URLError):
        return "could not connect: %s" % (error.reason,)
    return "%s: %s" % (type(error).__name__, error)


ARCHIVE_LATEST = "https://web.archive.org/web/2id_/%s"     # redirects to the latest capture, original bytes
ARCHIVE_STAMP = re.compile(r"/web/(\d{14})(?:id_)?/")


def find_archived_copy(url, timeout):
    """Find the web archive's latest copy of url. Returns (raw_url, timestamp) or None.

    The archive's lookup service is asked first. It times out now and then, so it gets
    a second try, and after that the archive is asked for its latest capture directly.
    Raises when the archive cannot be reached at all.
    """
    last_error = None
    for attempt in range(2):
        try:
            _, _, _, body = http_get(ARCHIVE_API + urllib.parse.quote(url, safe=""), timeout)
            answer = json.loads(body.decode("utf-8", "replace"))
        except Exception as error:  # noqa: BLE001
            last_error = error
            time.sleep(2)
            continue
        closest = answer.get("archived_snapshots", {}).get("closest")
        timestamp = str((closest or {}).get("timestamp", ""))
        if closest and closest.get("available") and str(closest.get("status")) == "200" and re.match(r"^\d{14}$", timestamp):
            # The "id_" form returns the original bytes without the archive's page banner.
            return "https://web.archive.org/web/%sid_/%s" % (timestamp, url), timestamp
        if not answer.get("error"):
            break               # a clear answer: the lookup service knows no usable copy
        time.sleep(2)           # the service reported its own failure; ask once more
    try:
        _status, final_url, _ctype, _body = http_get(ARCHIVE_LATEST % url, timeout)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None         # the archive has no copy
        raise
    except Exception:
        if last_error is not None:
            raise last_error
        raise
    stamp = ARCHIVE_STAMP.search(final_url or "")
    return (final_url, stamp.group(1)) if stamp else None


def looks_like_pdf(body):
    return body[:1024].lstrip().startswith(b"%PDF")


def unpacked(body):
    """Undo gzip compression that a server applied without saying so."""
    if body[:2] == b"\x1f\x8b":
        try:
            return gzip.decompress(body)
        except (OSError, EOFError):
            return body
    return body


def _pdftotext_path():
    """Full path of pdftotext, or None. A program lying in the working folder is never used."""
    found = shutil.which("pdftotext")
    if found and os.path.dirname(os.path.abspath(found)) == os.getcwd():
        return None
    return found


def _pdftotext(arguments, target):
    try:
        done = subprocess.run([_pdftotext_path(), "-enc", "UTF-8"] + arguments + [target],
                              capture_output=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired):
        return False
    if done.returncode != 0 or not os.path.exists(target):
        return False
    with open(target, encoding="utf-8", errors="replace") as handle:
        return bool(handle.read().strip())      # a scanned PDF gives page breaks and nothing else


def make_text(path, is_pdf):
    """Write text versions next to path. Returns (text_path, second_text_path); either can be None.

    Acts and forms carry margin notes and tables. An extraction that keeps the page layout
    puts table columns side by side, and one that follows the reading order keeps each
    cell whole. Both are written when pdftotext is present, so that a quoted passage can
    be found in either.
    """
    base = os.path.splitext(path)[0]
    text_path, flow_path = base + ".txt", base + ".flow.txt"
    if is_pdf:
        made = made_flow = None
        if _pdftotext_path():
            if _pdftotext(["-layout", path], text_path):
                made = text_path
            if _pdftotext([path], flow_path):
                made_flow = flow_path
        if not made:
            try:  # optional library; fine if it is missing
                try:
                    from pypdf import PdfReader
                except ImportError:
                    from PyPDF2 import PdfReader
                pages = [page.extract_text() or "" for page in PdfReader(path).pages]
                if any(p.strip() for p in pages):
                    with open(text_path, "w", encoding="utf-8") as handle:
                        handle.write("\n\n".join(pages))
                    made = text_path
            except Exception:
                pass
        if not made and made_flow:
            made, made_flow = made_flow, None
        return made, made_flow
    with open(path, "rb") as handle:
        markup = handle.read().decode("utf-8", "replace")
    with open(text_path, "w", encoding="utf-8") as handle:
        handle.write(html_to_text(markup))
    return text_path, None


def store(source_id, body, out_dir, suffix=""):
    is_pdf = looks_like_pdf(body)
    path = os.path.join(out_dir, "%s%s.%s" % (source_id, suffix, "pdf" if is_pdf else "html"))
    with open(path, "wb") as handle:
        handle.write(body)
    return path, is_pdf


def describe_file(path, is_pdf):
    with open(path, "rb") as handle:
        data = handle.read()
    text_path, second_text_path = make_text(path, is_pdf)
    info = {
        "file": os.path.basename(path),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "text_file": os.path.basename(text_path) if text_path else None,
    }
    if second_text_path:
        info["second_text_file"] = os.path.basename(second_text_path)
    if is_pdf and not text_path:
        info["text_note"] = "No text version could be made. Read the PDF directly."
    return info


def base_entry(source):
    return {
        "id": source["id"],
        "title": source["title"],
        "publisher": source.get("publisher"),
        "official_url": source.get("url"),
        "mode": "failed",
        "retrieved_at_utc": now_utc(),
    }


def get_with_fallback(url, timeout, allow_archive, entry, alt_urls=(), want_pdf=False):
    """Try the live URL, then any second official address, then an archived copy.

    Returns the body or None and fills entry.
    """
    for candidate in [url] + list(alt_urls):
        try:
            status, final_url, _ctype, body = http_get(candidate, timeout)
            if want_pdf and not looks_like_pdf(body):
                raise ValueError("answered with a page that is not a PDF, usually a block or error page")
        except Exception as error:  # noqa: BLE001 - every failure is reported, none is fatal
            if candidate == url:
                entry["live_error"] = describe_error(error)
            else:
                entry.setdefault("alt_errors", []).append("%s: %s" % (candidate, describe_error(error)))
            continue
        entry.update({"mode": "live", "http_status": status, "fetched_from": final_url})
        if candidate != url:
            entry["note"] = "Fetched from a second official address for the same document."
        return body
    if not allow_archive:
        return None
    try:
        archived = find_archived_copy(url, timeout)
    except Exception as error:  # noqa: BLE001
        entry["archive_error"] = "the web archive could not be asked: %s" % describe_error(error)
        return None
    if not archived:
        entry["archive_error"] = "the web archive has no usable copy (none, or its latest capture is not a normal page)"
        return None
    raw_url, stamp = archived
    try:
        status, _final, _ctype, body = http_get(raw_url, timeout)
        if want_pdf and not looks_like_pdf(body):
            raise ValueError("the archived copy is not a PDF")
    except Exception as error:  # noqa: BLE001
        entry["archive_error"] = describe_error(error)
        return None
    entry.update({
        "mode": "archive",
        "http_status": status,
        "fetched_from": raw_url,
        "archive_timestamp": stamp,
        "note": "Archived copy of the official URL, captured %s-%s-%s. The live document may have changed since."
                % (stamp[0:4], stamp[4:6], stamp[6:8]),
    })
    return body


def matches_expected_words(text, expected):
    normalized = " ".join(text.lower().split())
    return any(" ".join(words.lower().split()) in normalized for words in expected)


def lacks_expected_words(source, out_dir, entry):
    """True when the registry names words the document should contain and none of them is there.

    Some official pages answer with an empty shell or a block page and a normal status
    code. Such a page must not be taken for the document.
    """
    expected = source.get("expect") or []
    if not expected or not entry.get("text_file"):
        return False
    with open(os.path.join(out_dir, entry["text_file"]), encoding="utf-8", errors="replace") as handle:
        return not matches_expected_words(handle.read(), expected)


def fetch_document(source, out_dir, timeout, allow_archive):
    entry = base_entry(source)
    body = get_with_fallback(source["url"], timeout, allow_archive, entry, source.get("alt_urls") or (),
                             want_pdf=source.get("kind") == "pdf")
    if body is None:
        entry["mode"] = "failed"
        entry["note"] = ((source.get("fetch_note") or "") + " Download it in a browser and rerun with --local %s=PATH." % source["id"]).strip()
        return entry
    path, is_pdf = store(source["id"], body, out_dir)
    if source.get("kind") == "pdf" and not is_pdf:
        entry["mode"] = "failed"
        entry["unexpected_file"] = os.path.basename(path)
        entry["note"] = ("Expected a PDF but received a web page, which is usually a block or error page. "
                         "Download it in a browser and rerun with --local %s=PATH." % source["id"])
        return entry
    entry.update(describe_file(path, is_pdf))
    if lacks_expected_words(source, out_dir, entry):
        entry["mode"] = "failed"
        entry["unexpected_file"] = entry.get("file")
        entry["note"] = ("The address answered, but the page has none of the words this document should contain (%s). "
                         "It is probably an empty shell or a block page. Open the address in a browser, save the "
                         "document and rerun with --local %s=PATH." % ("; ".join(source["expect"]), source["id"]))
        return entry

    pages = source.get("pages")
    if pages and not is_pdf and entry.get("text_file"):
        # A paged list: read the following pages and join their text to the first.
        text_path = os.path.join(out_dir, entry["text_file"])
        with open(text_path, encoding="utf-8") as handle:
            joined = ["===== page 0: %s =====\n" % source["url"], handle.read()]
        fetched = 1
        for number in range(1, int(pages.get("last", 0)) + 1):
            page_url = source["url"] + ("&" if "?" in source["url"] else "?") + pages["query"].format(n=number)
            try:
                _s, _f, _c, page_body = http_get(page_url, timeout)
                page_text = html_to_text(page_body.decode("utf-8", "replace"))
                if not page_text.strip() or (source.get("expect") and not matches_expected_words(page_text, source["expect"])):
                    raise ValueError("page did not contain the expected listing")
            except Exception as error:  # noqa: BLE001
                joined.append("===== page %d could not be read: %s =====\n" % (number, describe_error(error)))
                continue
            store(source["id"], page_body, out_dir, suffix="_p%d" % number)
            joined.append("===== page %d: %s =====\n" % (number, page_url))
            joined.append(page_text)
            fetched += 1
            time.sleep(1)
        with open(text_path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(joined))
        entry["pages_read"] = fetched
        entry["pages_expected"] = int(pages.get("last", 0)) + 1
    return entry


def fetch_form(source, out_dir, timeout):
    """Submit a search form on an official site with the fields the registry names, and keep the answer.

    When the form cannot be worked, the source stays a look-up by hand.
    """
    entry = base_entry(source)
    by_hand = source.get("discover") or "Open the address in a browser and look the figure up by hand."
    fields = (source.get("form") or {}).get("fields") or {}
    try:
        status, final_url, body = http_form(source["url"], fields, timeout)
    except Exception as error:  # noqa: BLE001 - every failure is reported, none is fatal
        entry["live_error"] = describe_error(error)
        entry["mode"] = "manual"
        entry["note"] = by_hand
        return entry
    path, is_pdf = store(source["id"], body, out_dir)
    entry.update(describe_file(path, is_pdf))
    entry.update({"mode": "live", "http_status": status, "fetched_from": final_url, "form_fields": fields,
                  "note": "Answer of the official search form for the fields shown in form_fields."})
    if lacks_expected_words(source, out_dir, entry):
        entry["mode"] = "manual"
        entry["unexpected_file"] = entry.get("file")
        entry["note"] = "The form answered without the expected table. " + by_hand
    return entry


def fetch_indiacode_act(source, out_dir, timeout):
    """Read every section of an Act from India Code's public search API."""
    entry = base_entry(source)
    query = urllib.parse.quote('"%s"' % source["act_id"])
    sections, page, total_pages = [], 0, 1
    try:
        while page < total_pages:
            url = INDIACODE_SEARCH % (query, page)
            _status, _final, _ctype, body = http_get(url, timeout)
            result = json.loads(body.decode("utf-8", "replace"))["_embedded"]["searchResult"]
            total_pages = int(result.get("page", {}).get("totalPages", 1))
            for wrapper in result.get("_embedded", {}).get("objects", []):
                item = wrapper["_embedded"]["indexableObject"]
                meta = item.get("metadata", {})

                def value(key, meta=meta):
                    return (meta.get(key) or [{}])[0].get("value", "")

                if value("dc.identifier.act_id") != source["act_id"] or value("dc.identifier.collection") != "SECTION":
                    continue
                sections.append({
                    "section": value("dc.identifier.section_number"),
                    "order": value("dc.identifier.order_number"),
                    "title": item.get("name", ""),
                    "act": value("dc.identifier.act_name"),
                    "handle_url": INDIACODE_HANDLE % item.get("handle", ""),
                    "indiacode_record_date": value("dc.date.accessioned")[:10],
                    "text": clean_fragment(value("dc.identifier.section_page_note")),
                    "footnotes": clean_fragment(value("dc.identifier.section_footnote")),
                })
            page += 1
            time.sleep(1)
    except Exception as error:  # noqa: BLE001
        entry["live_error"] = describe_error(error)
        entry["note"] = "India Code could not be read. Open https://indiacode.gov.in/, search for the Act by title and read the sections there."
        return entry
    if not sections:
        entry["note"] = "India Code returned no sections for this Act. Search the site by the Act's title instead."
        return entry

    def sort_key(section):
        digits = re.match(r"\d+", section["order"] or section["section"] or "")
        return (int(digits.group()) if digits else 9999, section["section"])

    sections.sort(key=sort_key)
    json_path = os.path.join(out_dir, "%s.json" % source["id"])
    with open(json_path, "w", encoding="utf-8") as handle:
        json.dump(sections, handle, indent=2, ensure_ascii=False)
    text_path = os.path.join(out_dir, "%s.txt" % source["id"])
    with open(text_path, "w", encoding="utf-8") as handle:
        handle.write("%s\nSource: India Code (indiacode.gov.in), read %s. One record per section.\n"
                     "India Code can lag behind a recent amending Act. Check the amending Acts as well.\n\n"
                     % (sections[0]["act"], entry["retrieved_at_utc"]))
        for section in sections:
            handle.write("=" * 78 + "\nSection %s. %s\n%s (India Code record dated %s)\n\n%s\n"
                         % (section["section"], section["title"], section["handle_url"],
                            section["indiacode_record_date"], section["text"]))
            if section["footnotes"]:
                handle.write("\nFootnotes: %s\n" % section["footnotes"])
            handle.write("\n")
    data = open(json_path, "rb").read()
    entry.update({
        "mode": "live",
        "fetched_from": INDIACODE_SEARCH % (query, 0),
        "file": os.path.basename(json_path),
        "text_file": os.path.basename(text_path),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "sections": len(sections),
        "note": "India Code can lag behind a recent amending Act. Compare the record dates in the file with the amending Acts.",
    })
    return entry


def clean_fragment(markup):
    if not markup:
        return ""
    markup = re.sub(r"<br\s*/?>|</p>|<hr[^>]*>", "\n", markup)
    markup = re.sub(r"<[^>]+>", "", markup)
    markup = html_lib.unescape(markup)
    markup = re.sub(r"[ \t]+", " ", markup)
    return re.sub(r"\n\s*\n+", "\n", markup).strip()


def add_local(source, local_path, out_dir):
    entry = base_entry(source)
    entry.update({
        "mode": "local",
        "note": "File supplied by the user. Ask where and when they downloaded it, and record that in the report.",
    })
    with open(local_path, "rb") as handle:
        body = handle.read()
    path, is_pdf = store(source["id"], body, out_dir)
    entry.update(describe_file(path, is_pdf))
    entry["supplied_file"] = entry["file"]
    return entry


def fetch_one(source, out_dir, timeout, allow_archive):
    if not source.get("auto", True) or not source.get("url"):
        entry = base_entry(source)
        entry["mode"] = "manual"
        entry["note"] = source.get("discover") or source.get("use_for") or "Locate this document by hand; see official-sources.md."
        return entry
    if source.get("fetch") == "indiacode_act":
        return fetch_indiacode_act(source, out_dir, timeout)
    if source.get("fetch") == "form":
        return fetch_form(source, out_dir, timeout)
    return fetch_document(source, out_dir, timeout, allow_archive)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description="Fetch the official FAST-DS sources.")
    parser.add_argument("--out", default=os.path.join("fast-ds-check-work", "sources"),
                        help="Folder for downloaded documents and manifest.json (default: fast-ds-check-work/sources)")
    parser.add_argument("--registry", default=DEFAULT_REGISTRY, help="Path to official-sources.json")
    parser.add_argument("--only", default="", help="Comma-separated source ids, e.g. S3,S6,S7")
    parser.add_argument("--local", action="append", default=[], metavar="ID=PATH", help="Use a file the user downloaded for this source id")
    parser.add_argument("--no-archive", action="store_true", help="Do not fall back to archived copies")
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--list", action="store_true", help="Print the registry and exit")
    args = parser.parse_args(argv)

    with open(args.registry, encoding="utf-8") as handle:
        registry = json.load(handle)
    sources = registry["sources"]
    odd = [str(source.get("id")) for source in sources if not re.match(r"^S\d+$", str(source.get("id")))]
    if odd:
        parser.error("source ids must look like S12, got: %s" % ", ".join(odd))

    if args.list:
        for source in sources:
            print("%-4s %-5s %s\n     %s" % (source["id"], "core" if source.get("core") else "", source["title"], source.get("url") or "(locate by hand)"))
        return 0

    local = {}
    for item in args.local:
        if "=" not in item:
            parser.error("--local needs ID=PATH")
        key, value = item.split("=", 1)
        if not os.path.isfile(value):
            parser.error("file not found: %s" % value)
        local[key.strip()] = value
    wanted = {s.strip() for s in args.only.split(",") if s.strip()}
    unknown = (wanted | set(local)) - {s["id"] for s in sources}
    if unknown:
        parser.error("unknown source id(s): %s" % ", ".join(sorted(unknown)))

    skill_folder = os.path.realpath(os.path.join(HERE, ".."))
    if os.path.realpath(args.out).startswith(skill_folder + os.sep):
        print("Note: %s is inside the skill folder. Run this from the folder the person works in, "
              "so that working files stay out of the installed skill." % args.out, file=sys.stderr)
    os.makedirs(args.out, exist_ok=True)
    manifest_path = os.path.join(args.out, "manifest.json")
    try:
        with open(manifest_path, encoding="utf-8") as handle:
            kept = dict((entry["id"], entry) for entry in json.load(handle)["sources"])
    except (OSError, ValueError, KeyError, TypeError):
        kept = {}

    def save(complete):
        with open(manifest_path, "w", encoding="utf-8") as handle:
            json.dump({"tool": "fast-ds-check fetch_sources.py", "run_at_utc": now_utc(), "complete": complete,
                       "registry_reviewed_on": registry.get("registry_reviewed_on"),
                       "sources": [kept[source["id"]] for source in sources if source["id"] in kept]},
                      handle, indent=2, ensure_ascii=False)

    entries = []
    for source in sources:
        if wanted and source["id"] not in wanted and source["id"] not in local:
            continue
        kept.pop(source["id"], None)    # its files are about to change, so the old entry must not describe them
        save(False)
        if source["id"] in local:
            entry = add_local(source, local[source["id"]], args.out)
        else:
            entry = fetch_one(source, args.out, args.timeout, not args.no_archive)
            time.sleep(1)  # be gentle with public servers
        entry["core"] = bool(source.get("core"))
        entries.append(entry)
        kept[source["id"]] = entry
        save(False)
    save(True)

    print("%-4s %-5s %-8s %-12s %s" % ("id", "core", "mode", "file", "title"))
    for entry in entries:
        print("%-4s %-5s %-8s %-12s %s" % (entry["id"], "core" if entry["core"] else "", entry["mode"],
                                           entry.get("text_file") or entry.get("file") or "-", entry["title"][:78]))
        if entry["mode"] == "archive":
            stamp = entry.get("archive_timestamp", "")
            print("     archived copy of the official URL, captured %s-%s-%s (live site said: %s)"
                  % (stamp[0:4], stamp[4:6], stamp[6:8], entry.get("live_error", "?")))
        if entry["mode"] in ("failed", "manual"):
            reasons = [r for r in (entry.get("live_error"), entry.get("archive_error")) if r]
            print("     %s%s" % ("; ".join(reasons) + ". " if reasons else "", (entry.get("note") or "").strip()))
        if entry.get("text_note"):
            print("     %s Install pdftotext (Poppler) or the pypdf package and run again to get a text version." % entry["text_note"])
        if entry.get("pages_expected") and entry.get("pages_read", 0) < entry["pages_expected"]:
            print("     only %d of %d pages of this list were read" % (entry["pages_read"], entry["pages_expected"]))
    missing_core = [source["id"] for source in sources if source.get("core")
                    and kept.get(source["id"], {}).get("mode") in (None, "failed", "manual")]
    print("\nmanifest: %s" % manifest_path)
    if missing_core:
        print("core sources still missing: %s" % ", ".join(missing_core))
    else:
        print("all core sources are on disk")
    return 1 if missing_core else 0


if __name__ == "__main__":
    sys.exit(main())
