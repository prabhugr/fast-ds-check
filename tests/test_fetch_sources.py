"""Offline tests for skills/fast-ds-check/scripts/fetch_sources.py.

No test here opens a network connection. The script's one network function is replaced
by a stand-in that answers from a table, and the registry is an invented one in
tests/fixtures.

Run from the repository root:
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v

Each test writes into a temporary folder that is removed afterwards. Set
FDS_KEEP_TEST_OUTPUT=1 to keep those folders for inspection.
"""

import contextlib
import gzip
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
import urllib.request

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "fast-ds-check", "scripts", "fetch_sources.py")
REGISTRY = os.path.join(ROOT, "tests", "fixtures", "registry-sample.json")
BAD_REGISTRY = os.path.join(ROOT, "tests", "fixtures", "registry-bad-id.json")

PAGE = b"<html><head><title>t</title></head><body><p>These are the sample words of the page.</p></body></html>"
SHELL = b"<html><head><title>t</title></head><body><p>Nothing to see.</p></body></html>"
PDF = b"%PDF-1.4 not a real document, only the first bytes of one"
STAMP = "20010203040506"


def load():
    spec = importlib.util.spec_from_file_location("fds_fetch_sources", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.time.sleep = lambda seconds: None
    return module


@contextlib.contextmanager
def work_folder():
    if os.environ.get("FDS_KEEP_TEST_OUTPUT"):
        yield tempfile.mkdtemp(prefix="fds-test-")
    else:
        with tempfile.TemporaryDirectory(prefix="fds-test-") as folder:
            yield folder


def refused(url, code=403):
    return urllib.error.HTTPError(url, code, "Forbidden", {}, None)


class FetchTests(unittest.TestCase):
    def setUp(self):
        self.fetch = load()
        self.calls = []

    def run_fetch(self, folder, routes, *argv, registry=REGISTRY):
        def stand_in(url, timeout):
            self.calls.append(url)
            answer = routes(url)
            if isinstance(answer, Exception):
                raise answer
            return answer
        self.fetch.http_get = stand_in
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                code = self.fetch.main(["--out", folder, "--registry", registry] + list(argv))
            except SystemExit as stop:
                code = stop.code
        manifest = None
        path = os.path.join(folder, "manifest.json")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                manifest = json.load(handle)
        return code, out.getvalue(), manifest

    @staticmethod
    def entry(manifest, source_id):
        return [e for e in manifest["sources"] if e["id"] == source_id][0]

    def test_page_from_the_official_address_is_live(self):
        with work_folder() as folder:
            code, out, manifest = self.run_fetch(folder, lambda url: (200, url, "text/html", PAGE), "--only", "S1")
            entry = self.entry(manifest, "S1")
            self.assertEqual(entry["mode"], "live")
            self.assertEqual(entry["fetched_from"], "https://www.incometax.gov.in/sample/page")
            with open(os.path.join(folder, entry["text_file"]), encoding="utf-8") as handle:
                self.assertIn("sample words", handle.read())
            self.assertTrue(manifest["complete"])
            self.assertEqual(code, 1, "S2 is a core source and was not fetched in this run")
            self.assertIn("core sources still missing: S2", out)

    def test_page_without_the_expected_words_is_not_taken_for_the_document(self):
        with work_folder() as folder:
            _, _, manifest = self.run_fetch(folder, lambda url: (200, url, "text/html", SHELL), "--only", "S1")
            entry = self.entry(manifest, "S1")
            self.assertEqual(entry["mode"], "failed")
            self.assertIn("sample words", entry["note"])

    def test_blocked_news_page_is_excluded_from_pages_read(self):
        source = {"id": "S2", "title": "Sample news", "url": "https://www.incometax.gov.in/news",
                  "kind": "html", "expect": ["sample words"], "pages": {"last": 2, "query": "page={n}"}}
        self.fetch.http_get = lambda url, timeout: (200, url, "text/html", SHELL if url.endswith("1") else PAGE)
        with work_folder() as folder:
            entry = self.fetch.fetch_document(source, folder, timeout=1, allow_archive=False)
            self.assertEqual((entry["mode"], entry["pages_read"], entry["pages_expected"]), ("live", 2, 3))
            with open(os.path.join(folder, entry["text_file"]), encoding="utf-8") as handle:
                self.assertIn("page 1 could not be read", handle.read())

    def test_block_page_in_place_of_a_pdf_leads_to_the_second_address(self):
        def routes(url):
            if "incometaxindia" in url:
                return (200, url, "text/html", SHELL)
            return (200, url, "application/pdf", PDF)
        with work_folder() as folder:
            _, _, manifest = self.run_fetch(folder, routes, "--only", "S2")
            entry = self.entry(manifest, "S2")
            self.assertEqual(entry["mode"], "live")
            self.assertEqual(entry["fetched_from"], "https://egazette.gov.in/sample/doc.pdf")
            self.assertIn("not a PDF", entry["live_error"])
            self.assertIn("second official address", entry["note"])

    def test_archived_copy_is_labelled_as_such_with_its_capture_time(self):
        latest = "https://web.archive.org/web/%sid_/https://www.incometaxindia.gov.in/sample/faq.pdf" % STAMP
        def routes(url):
            if url.startswith("https://www.incometaxindia.gov.in"):
                return refused(url)
            if url.startswith("https://archive.org/wayback/available"):
                return (200, url, "application/json", b'{"archived_snapshots": {}, "error": {"code": "timeout"}}')
            return (200, latest, "application/pdf", PDF)
        with work_folder() as folder:
            _, out, manifest = self.run_fetch(folder, routes, "--only", "S3")
            entry = self.entry(manifest, "S3")
            self.assertEqual(entry["mode"], "archive")
            self.assertEqual(entry["archive_timestamp"], STAMP)
            self.assertEqual(entry["fetched_from"], latest)
            self.assertIn("HTTP 403", entry["live_error"])
            self.assertIn("captured 2001-02-03", out)
            lookups = [url for url in self.calls if url.startswith("https://archive.org/wayback/available")]
            self.assertEqual(len(lookups), 2, "the lookup service gets a second try when it reports its own failure")

    def test_document_nobody_can_serve_is_failed_with_the_reasons(self):
        def routes(url):
            if "archive.org" in url:
                return refused(url, 404)
            return refused(url)
        with work_folder() as folder:
            _, _, manifest = self.run_fetch(folder, routes, "--only", "S3")
            entry = self.entry(manifest, "S3")
            self.assertEqual(entry["mode"], "failed")
            self.assertIn("HTTP 403", entry["live_error"])
            self.assertTrue(entry["archive_error"])
            self.assertIn("--local S3=PATH", entry["note"])

    def test_archive_is_not_used_when_switched_off(self):
        with work_folder() as folder:
            _, _, manifest = self.run_fetch(folder, lambda url: refused(url), "--only", "S3", "--no-archive")
            self.assertEqual(self.entry(manifest, "S3")["mode"], "failed")
            self.assertFalse([url for url in self.calls if "archive.org" in url])

    def test_second_run_for_one_source_keeps_the_entries_of_the_others(self):
        with work_folder() as folder:
            self.run_fetch(folder, lambda url: (200, url, "text/html", PAGE), "--only", "S1")
            _, _, manifest = self.run_fetch(folder, lambda url: refused(url), "--only", "S3", "--no-archive")
            self.assertEqual([e["id"] for e in manifest["sources"]], ["S1", "S3"])
            self.assertEqual(self.entry(manifest, "S1")["mode"], "live")

    def test_local_manifest_uses_only_the_public_source_id_for_the_filename(self):
        with work_folder() as folder:
            supplied = os.path.join(folder, "downloaded.html")
            with open(supplied, "wb") as handle:
                handle.write(PAGE)
            _, _, manifest = self.run_fetch(folder, lambda url: refused(url), "--local", "S1=" + supplied)
            entry = self.entry(manifest, "S1")
            self.assertEqual(entry["mode"], "local")
            self.assertEqual(entry["supplied_file"], entry["file"])
            self.assertNotIn("downloaded.html", json.dumps(entry))
            self.assertNotIn(folder, json.dumps(entry))

    def test_source_marked_for_looking_up_by_hand_is_not_fetched(self):
        with work_folder() as folder:
            _, _, manifest = self.run_fetch(folder, lambda url: refused(url), "--only", "S4")
            self.assertEqual(self.entry(manifest, "S4")["mode"], "manual")
            self.assertEqual(self.calls, [])

    def run_form(self, folder, answer):
        seen = []

        def stand_in(url, fields, timeout):
            seen.append((url, dict(fields)))
            if isinstance(answer, Exception):
                raise answer
            return 200, url, answer
        self.fetch.http_form = stand_in
        _, _, manifest = self.run_fetch(folder, lambda url: refused(url), "--only", "S5")
        return self.entry(manifest, "S5"), seen

    def test_search_form_is_submitted_with_the_fields_the_registry_names(self):
        table = b"<html><body><h1>Sample rate table</h1><table><tr><td>01/02/2001</td><td>12.3456</td></tr></table></body></html>"
        with work_folder() as folder:
            entry, seen = self.run_form(folder, table)
            self.assertEqual(seen, [("https://www.rbi.org.in/sample/form", {"txtFromDate": "01/02/2001", "btnSubmit": " GO "})])
            self.assertEqual(entry["mode"], "live")
            self.assertEqual(entry["form_fields"]["txtFromDate"], "01/02/2001")
            with open(os.path.join(folder, entry["text_file"]), encoding="utf-8") as handle:
                self.assertIn("12.3456", handle.read())
            self.assertEqual(self.calls, [], "a form source is not fetched as a plain page")

    def test_search_form_that_cannot_be_worked_stays_a_look_up_by_hand(self):
        with work_folder() as folder:
            entry, _ = self.run_form(folder, refused("https://www.rbi.org.in/sample/form"))
            self.assertEqual(entry["mode"], "manual")
            self.assertEqual(entry["note"], "Work the form by hand.")
            self.assertIn("403", entry["live_error"])

    def test_search_form_answer_without_the_table_is_not_taken_for_it(self):
        with work_folder() as folder:
            entry, _ = self.run_form(folder, SHELL)
            self.assertEqual(entry["mode"], "manual")
            self.assertIn("Work the form by hand.", entry["note"])

    def test_hidden_fields_of_a_form_are_read(self):
        page = ('<form><input type="hidden" name="__VIEWSTATE" value="a&amp;b" />'
                '<input name="q" type="text" value="typed"><input type=\'hidden\' name=\'token\' value=\'\'></form>')
        self.assertEqual(self.fetch.hidden_fields(page), {"__VIEWSTATE": "a&b", "token": ""})

    def test_registry_with_an_odd_source_id_is_refused(self):
        with work_folder() as folder:
            code, _, manifest = self.run_fetch(folder, lambda url: (200, url, "text/html", PAGE), registry=BAD_REGISTRY)
            self.assertEqual(code, 2)
            self.assertIsNone(manifest)


class AddressTests(unittest.TestCase):
    def setUp(self):
        self.fetch = load()

    def test_only_https_addresses_on_official_hosts_are_opened(self):
        allowed = self.fetch.allowed
        self.assertTrue(allowed("https://www.incometax.gov.in/iec/foportal/"))
        self.assertTrue(allowed("https://web.archive.org/web/2id_/https://www.incometaxindia.gov.in/x.pdf"))
        self.assertFalse(allowed("http://www.incometax.gov.in/iec/foportal/"))
        self.assertFalse(allowed("https://incometax.gov.in.example.com/x"))
        self.assertFalse(allowed("https://example.com/www.incometax.gov.in"))
        self.assertFalse(allowed("file:///etc/hosts"))
        with self.assertRaises(ValueError):
            self.fetch.http_get("https://example.com/", 1)

    def test_redirect_away_from_the_official_hosts_is_refused(self):
        handler = self.fetch._OfficialOnly()
        request = urllib.request.Request("https://www.incometax.gov.in/a")
        with self.assertRaises(urllib.error.HTTPError):
            handler.redirect_request(request, None, 302, "Found", {}, "https://example.com/b")

    def test_compressed_answer_is_unpacked(self):
        self.assertEqual(self.fetch.unpacked(gzip.compress(PDF)), PDF)
        self.assertEqual(self.fetch.unpacked(PDF), PDF)

    def test_page_text_drops_scripts_and_survives_an_unclosed_head(self):
        text = self.fetch.html_to_text("<html><head><title>x<body><script>var a=1;</script><p>Kept line.</p></body></html>")
        self.assertIn("Kept line.", text)
        self.assertNotIn("var a", text)


if __name__ == "__main__":
    unittest.main()
