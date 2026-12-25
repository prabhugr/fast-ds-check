"""Offline tests for skills/fast-ds-check/scripts/verify_rules.py.

The sources and rules used here are invented and live in tests/fixtures. Nothing in
them states a rule of the real scheme.

Run from the repository root:
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
"""

import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "fast-ds-check", "scripts", "verify_rules.py")
FIXTURES = os.path.join(ROOT, "tests", "fixtures")
SOURCES = os.path.join(FIXTURES, "sources")
RULES = os.path.join(FIXTURES, "rules-sample.md")
BAD_RULES = os.path.join(FIXTURES, "rules-bad.md")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


verify = load(SCRIPT, "fds_verify_rules")


def run(*argv):
    """Call main() in-process. Returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = verify.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def report(*extra):
    code, out, _ = run("--rules", RULES, "--sources", SOURCES, "--json", *extra)
    return code, json.loads(out)


def rule(data, rule_id):
    return [r for r in data["rules"] if r["id"] == rule_id][0]


class SquashTests(unittest.TestCase):
    def test_spacing_hyphens_quotes_and_case_do_not_matter(self):
        left = verify.squash('Thirty-\nfour  "Forms", payable')
        right = verify.squash("thirty four \u201cforms\u201d,payable")
        self.assertEqual(left, right)

    def test_digits_are_kept(self):
        self.assertEqual(verify.squash("1,234 rupees"), "1234rupees")
        self.assertNotEqual(verify.squash("1,234 rupees"), verify.squash("1,235 rupees"))

    def test_quote_cannot_start_or_end_inside_a_word(self):
        hay, glued = verify.squash_marks("Claims are invalid for all payments in offices.")
        for quote in ("valid for all payments", "all payments in office"):
            self.assertFalse(verify.found(verify.squash(quote), hay, glued), quote)
        self.assertTrue(verify.found(verify.squash("invalid for all payments"), hay, glued))

    def test_grouped_number_at_quote_boundary_is_one_number(self):
        hay, glued = verify.squash_marks("Amount 1,234 rupees is due.")
        self.assertFalse(verify.found(verify.squash("234 rupees is due"), hay, glued))
        self.assertTrue(verify.found(verify.squash("1,234 rupees is due"), hay, glued))


class QuoteStatusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code, cls.data = report()

    def test_quote_found_in_downloaded_document(self):
        found = rule(self.data, "R1.1")
        self.assertEqual(found["status"], "CONFIRMED")
        self.assertEqual(found["basis"], ["S1 downloaded copy, fetched 2001-02-03T04:05:00Z"])

    def test_quote_found_across_a_line_break_in_an_archived_copy(self):
        found = rule(self.data, "R2.1")
        self.assertEqual(found["status"], "CONFIRMED")
        self.assertEqual(found["basis"], ["S2 archived copy captured 2001-01-02"])
        self.assertEqual(found["values_requiring_review"], [{"name": "period", "value": "3 months"}])
        self.assertEqual(found["values"][0]["name"], "fee")

    def test_quote_found_in_a_copy_the_person_supplied(self):
        self.assertEqual(rule(self.data, "R5.1")["basis"], ["S4 copy supplied by the person"])

    def test_reworded_passage_is_reported_as_close_with_the_official_words(self):
        found = rule(self.data, "R3.1")
        self.assertEqual(found["status"], "READ THE SOURCE")
        quote = found["quotes"][0]
        self.assertEqual(quote["status"], "CLOSE")
        self.assertIn("7th day of Smarch", quote["passage"])
        self.assertGreaterEqual(quote["score"], verify.CLOSE_SCORE)

    def test_absent_passage_is_not_found(self):
        found = rule(self.data, "R3.2")
        self.assertEqual(found["status"], "READ THE SOURCE")
        self.assertEqual(found["quotes"][0]["status"], "NOT FOUND")

    def test_document_the_run_did_not_fetch(self):
        self.assertEqual(rule(self.data, "R4.1")["status"], "NOT CHECKED")
        partly = rule(self.data, "R4.2")
        self.assertEqual(partly["status"], "PARTLY CONFIRMED")
        self.assertEqual([q["status"] for q in partly["quotes"]], ["CONFIRMED", "SOURCE MISSING"])

    def test_summary_and_exit_code(self):
        self.assertEqual(self.code, 1)
        self.assertEqual(self.data["summary"], {"rules": 7, "CONFIRMED": 3, "PARTLY CONFIRMED": 1,
                                                "READ THE SOURCE": 2, "NOT CHECKED": 1})

    def test_snapshot_date_and_age(self):
        self.assertEqual(self.data["snapshot_date"], "2001-01-01")
        self.assertGreater(self.data["snapshot_age_days"], verify.OLD_SNAPSHOT_DAYS)


class NewsWatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, data = report()
        cls.by_status = {}
        for item in data["news"]:
            cls.by_status.setdefault(item["status"], []).append(item)

    def test_a_line_the_snapshot_lists_is_known(self):
        self.assertEqual(len(self.by_status["KNOWN"]), 1)
        self.assertIn("sets out the Disclosure Scheme sample rules", self.by_status["KNOWN"][0]["line"])

    def test_a_line_about_a_change_is_new_even_when_it_names_a_known_item(self):
        lines = [item["line"] for item in self.by_status["NEW"]]
        self.assertTrue(any("has been amended to extend" in line for line in lines), lines)

    def test_scheme_name_written_with_another_dash_is_still_noticed(self):
        lines = [item["line"] for item in self.by_status["NEW"]]
        self.assertTrue(any("FAST\u2013DS" in line for line in lines), lines)
        self.assertTrue(any("FAST-DS sample window" in line for line in lines), lines)

    def test_dated_item_since_the_snapshot_is_listed_even_if_it_does_not_name_the_scheme(self):
        later = self.by_status["LATER"]
        self.assertEqual(len(later), 1)
        self.assertTrue(later[0]["line"].startswith("2001-01-05"))
        self.assertIn("names nothing in particular", later[0]["line"])
        self.assertFalse(any("older sample item" in item["line"] for items in self.by_status.values() for item in items))

    def test_a_page_that_was_not_fetched_is_reported(self):
        self.assertEqual([item["source"] for item in self.by_status["NOT READ"]], ["S12"])

    def test_news_lists_the_age_of_archived_and_downloaded_material(self):
        by_source = {item["source"]: item["line"] for item in self.by_status["SOURCE"]}
        self.assertIn("2001-01-02", by_source["S2"])
        self.assertIn("2001-02-03", by_source["S1"])

    def test_incomplete_pagination_is_reported_alongside_available_news(self):
        get_source, _, _, _ = verify.load_sources(SOURCES)
        get_source("S2").entry.update(pages_expected=3, pages_read=1)
        items = verify.news_watch(get_source, [], "2001-01-01")
        self.assertTrue(any(item["source"] == "S2" and item["status"] == "PARTIAL"
                            and "1 of 3" in item["line"] for item in items))
        self.assertTrue(any(item["source"] == "S2" and item["status"] == "LATER" for item in items))


class FigureTests(unittest.TestCase):
    """A quote must not be confirmed by a different figure that shares its digits."""

    @classmethod
    def setUpClass(cls):
        cls.code, out, _ = run("--rules", os.path.join(FIXTURES, "rules-edge.md"), "--sources", SOURCES, "--json")
        cls.data = json.loads(out)

    def test_fifteen_is_not_found_in_one_point_five(self):
        self.assertEqual(rule(self.data, "R7.1")["status"], "READ THE SOURCE")

    def test_a_figure_at_the_edge_of_a_quote_is_not_cut_out_of_a_longer_one(self):
        self.assertEqual(rule(self.data, "R7.2")["status"], "READ THE SOURCE")

    def test_the_exact_figure_is_confirmed(self):
        self.assertEqual(rule(self.data, "R7.3")["status"], "CONFIRMED")

    def test_byte_order_mark_and_indented_lines_are_read(self):
        self.assertEqual(self.data["snapshot_date"], "2001-01-01")
        self.assertEqual(self.data["errors"], [])
        self.assertEqual(len(rule(self.data, "R7.3")["quotes"]), 1)

    def test_squash_keeps_a_decimal_point_between_digits_only(self):
        self.assertEqual(verify.squash("1.5 per cent."), "1.5percent")
        self.assertEqual(verify.squash("Rs. 5"), "rs5")

    def test_fee_changed_in_snapshot_is_withheld_even_when_quote_matches(self):
        with tempfile.TemporaryDirectory() as folder:
            altered = Path(folder, "rules.md")
            sample = Path(RULES).read_text(encoding="utf-8")
            altered.write_text(sample.replace("fee = 1234", "fee = 999999").replace(
                "The sample fee is a fixed amount", "The sample fee is 999,999 rupees"), encoding="utf-8")
            args = ("--rules", str(altered), "--sources", SOURCES, "--only", "R2.1")
            code, out, _ = run(*args, "--json")
            result = rule(json.loads(out), "R2.1")
            self.assertEqual(code, 1)
            self.assertEqual(result["quotes"][0]["status"], "CONFIRMED")
            self.assertEqual(result["status"], "READ THE SOURCE")
            self.assertEqual(result["withheld_values"], ["fee"])
            self.assertEqual(result["values"], [])
            table = run(*args, "--table")[1]
            self.assertNotIn("999,999", table)
            self.assertIn("withheld figures requiring source review: fee", table)

    def test_currency_and_percentage_cannot_be_supported_by_unrelated_section_number(self):
        amounts = set(verify.quoted_figures("Section 60 provides that the fee is Rs. 2.5 lakh, at thirty per cent."))
        for value in ({"name": "fee", "value": "60"}, {"name": "rate", "value": "60 percent"}):
            self.assertNotIn(verify.financial_value(value), amounts)
        for value in ({"name": "fee", "value": "250000"}, {"name": "rate", "value": "30 percent"}):
            self.assertIn(verify.financial_value(value), amounts)


class LeftoverFileTests(unittest.TestCase):
    """With a manifest, only the files it names for this run are read."""

    @classmethod
    def setUpClass(cls):
        _, out, _ = run("--rules", os.path.join(FIXTURES, "rules-stale.md"),
                        "--sources", os.path.join(FIXTURES, "sources-stale"), "--json")
        cls.data = json.loads(out)

    def test_text_fetched_in_this_run_is_read(self):
        self.assertEqual(rule(self.data, "R8.1")["status"], "CONFIRMED")

    def test_second_text_file_the_manifest_does_not_name_is_ignored(self):
        self.assertEqual(rule(self.data, "R8.2")["status"], "READ THE SOURCE")

    def test_text_file_of_a_failed_fetch_is_ignored(self):
        found = rule(self.data, "R8.3")
        self.assertEqual(found["status"], "NOT CHECKED")
        self.assertEqual(found["quotes"][0]["status"], "SOURCE MISSING")

    def test_document_without_a_text_version_is_named_as_such(self):
        found = rule(self.data, "R8.4")
        self.assertEqual(found["quotes"][0]["status"], "NO TEXT VERSION")
        self.assertEqual(found["status"], "READ THE SOURCE")

    def test_old_fetch_is_flagged(self):
        self.assertGreater(self.data["sources_age_days"], 1)


class CommandLineTests(unittest.TestCase):
    def test_only_filter_by_group_and_by_sub_rule(self):
        code, data = report("--only", "R1,R2.1")
        self.assertEqual(code, 0)
        self.assertEqual([r["id"] for r in data["rules"]], ["R1.1", "R2.1"])

    def test_text_report_names_each_rule_and_explains_the_results(self):
        code, out, _ = run("--rules", RULES, "--sources", SOURCES)
        self.assertEqual(code, 1)
        for expected in ("R1.1", "CONFIRMED", "READ THE SOURCE", "nearest passage",
                         "News watch", "What each result means", "more than 30 days old"):
            self.assertIn(expected, out)

    def test_format_errors_are_listed_and_exit_code_is_two(self):
        code, out, _ = run("--rules", BAD_RULES, "--sources", SOURCES, "--json")
        self.assertEqual(code, 2)
        errors = " | ".join(json.loads(out)["errors"])
        for expected in ("R1.1 appears twice", "R1.1 has no Statement line", "needs the form 'name = value'",
                         "R2.1 is not under its own", "cannot read", "R2.1 has no Quote line",
                         "R3.1 has a quote of 3 words"):
            self.assertIn(expected, errors)

    def test_table_gives_report_rows_with_exact_words_locator_and_status(self):
        code, out, _ = run("--rules", RULES, "--sources", SOURCES, "--table")
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertEqual(lines[0], "| Rule | Snapshot summary for review | Quoted words | Source and stated locator | Quote check |")
        row = [line for line in lines if line.startswith("| R1.1 ")][0]
        self.assertIn("The sample window closes on the 7th day of Smarch", row)
        self.assertIn("| S1; sample page, line 2 | matched in downloaded copy, fetched 2001-02-03T04:05:00Z |", row)
        self.assertNotIn("confirmed live", out)
        self.assertIn("confirmed in archived copy, captured 2001-01-02", out)
        self.assertIn("confirmed in a copy the person supplied", out)
        self.assertIn("read the source: these words were not found word for word", out)
        self.assertIn("snapshot only, snapshot dated 2001-01-01 (document not read in this run)", out)
        # a rule with two quotes gets a second row whose first two cells are empty
        self.assertTrue(any(line.startswith("|  |  | \"This sentence sits in a document") for line in lines))
        self.assertIn("Rules: 7. Quotes:", lines[-1])
        self.assertNotIn("What each result means", out)

    def test_table_keeps_a_pipe_inside_a_cell(self):
        self.assertEqual(verify.cell("a | b\n c"), "a \\| b c")

    def test_advisory_warnings_are_printed_only_with_lint(self):
        short = os.path.join(FIXTURES, "rules-lint.md")
        code, plain, _ = run("--rules", short, "--sources", SOURCES)
        self.assertEqual(code, 0)
        self.assertNotIn("Format warnings", plain)
        linted = run("--rules", short, "--sources", SOURCES, "--lint")[1]
        self.assertIn("Format warnings", linted)
        self.assertIn("R1.1 quote has 5 words (advised 8 to 70)", linted)

    def test_help_explains_the_exit_status(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            verify.main(["--help"])
        self.assertIn("Exit status: 0 when all quotations and checked financial figures match",
                      " ".join(out.getvalue().split()))

    def test_missing_folder_or_file_is_a_usage_error(self):
        self.assertEqual(run("--rules", RULES, "--sources", os.path.join(FIXTURES, "no-such-folder"))[0], 2)
        self.assertEqual(run("--rules", os.path.join(FIXTURES, "no-such-file.md"), "--sources", SOURCES)[0], 2)

    def test_unknown_rule_id_matches_nothing(self):
        self.assertEqual(run("--rules", RULES, "--sources", SOURCES, "--only", "R99")[0], 2)

    def test_unknown_rule_alongside_a_valid_rule_is_still_an_error(self):
        code, data = report("--only", "R1,R99.2")
        self.assertEqual(code, 2)
        self.assertIn("R99.2", " ".join(data["errors"]))
        self.assertEqual(data["summary"]["CONFIRMED"], 1)


class RuleSetTests(unittest.TestCase):
    """The snapshot is an index file plus one file per rule group in a folder."""

    def test_a_file_and_a_folder_are_read_as_one_snapshot_in_rule_order(self):
        code, out, _ = run("--rules", RULES, os.path.join(FIXTURES, "rules-set"), "--sources", SOURCES, "--json")
        data = json.loads(out)
        self.assertEqual(code, 1)
        ids = [r["id"] for r in data["rules"]]
        self.assertEqual(ids[-2:], ["R6.1", "R6.2"])
        self.assertEqual(rule(data, "R6.1")["file"], "R06.md")
        self.assertEqual(rule(data, "R6.1")["status"], "CONFIRMED")
        self.assertEqual(data["snapshot_date"], "2001-01-01")

    def test_an_entry_id_used_in_two_files_is_a_format_error(self):
        code, out, _ = run("--rules", RULES, os.path.join(FIXTURES, "rules-dup"), "--sources", SOURCES, "--json")
        self.assertEqual(code, 2)
        self.assertIn("R1.1 also appears in rules-sample.md", " | ".join(json.loads(out)["errors"]))

    def test_default_location_is_the_index_and_the_rules_folder(self):
        paths = verify.default_rule_paths(os.path.dirname(SCRIPT))
        self.assertEqual([os.path.basename(path) for path in paths], ["rules.md", "rules"])


if __name__ == "__main__":
    unittest.main()
