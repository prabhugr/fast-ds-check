"""Checks on the skill's own files: structure, cross-references and hygiene.

These tests read the repository only. They need no network.

Run from the repository root:
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
"""

import contextlib
import importlib.util
import io
import json
import os
import re
import sys
import unittest

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "fast-ds-check")
REFS = os.path.join(SKILL, "references")
RULE_GROUPS = ["R%d" % n for n in range(1, 27)]
PROSE_FILES = ["SKILL.md", "references/questionnaire.md", "references/documents.md",
               "references/decision-flow.md", "references/report-template.md",
               "references/rule-map.md", "references/official-sources.md"]
VERDICTS = ["NO GAP FOUND", "SCHEME NOT AVAILABLE", "DECLARATION INDICATED",
            "ANOTHER ROUTE MAY COVER IT", "CANNOT CONCLUDE YET"]
TEXT_SUFFIXES = (".md", ".json", ".py", ".txt", ".csv", ".svg", ".yml", ".yaml", ".toml", ".cfg", "LICENSE", ".gitignore")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as handle:
        return handle.read()


def repo_text_files():
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "fast-ds-check-work")]
        for name in files:
            if name.endswith(TEXT_SUFFIXES):
                yield os.path.join(folder, name)


verify = load(os.path.join(SKILL, "scripts", "verify_rules.py"), "fds_verify_rules_for_files")
bundle = load(os.path.join(ROOT, "tools", "build_single_file.py"), "fds_build_single_file")


class SkillFileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill_md = read(SKILL, "SKILL.md")
        match = re.match(r"\A---\n(.*?)\n---\n", cls.skill_md, re.S)
        cls.frontmatter = match.group(1) if match else ""

    def field(self, name):
        match = re.search(r'^%s:\s*"?(.*?)"?\s*$' % re.escape(name), self.frontmatter, re.M)
        return match.group(1) if match else None

    def test_frontmatter_follows_the_agent_skills_format(self):
        self.assertEqual(self.field("name"), "fast-ds-check")
        self.assertEqual(os.path.basename(SKILL), self.field("name"), "folder name and skill name differ")
        description = self.field("description")
        self.assertTrue(description)
        self.assertLessEqual(len(description), 1024)
        self.assertNotIn("<", description)
        self.assertNotIn(">", description)
        self.assertLessEqual(len(self.field("compatibility") or ""), 500)

    def test_skill_body_is_short_enough_to_load_whole(self):
        self.assertLess(self.skill_md.count("\n"), 500)

    def test_every_file_named_in_the_skill_exists(self):
        named = set(re.findall(r"`((?:references|scripts)/[A-Za-z0-9_.\-]+)`", self.skill_md))
        self.assertGreaterEqual(len(named), 10)
        for relative in sorted(named):
            self.assertTrue(os.path.isfile(os.path.join(SKILL, relative)), "missing " + relative)

    def test_every_verdict_label_is_used_consistently(self):
        for relative in ("SKILL.md", "references/decision-flow.md", "references/report-template.md"):
            text = read(SKILL, relative)
            for label in VERDICTS:
                self.assertIn(label, text, "%s lacks the verdict %s" % (relative, label))


class RulesSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths = verify.default_rule_paths(os.path.join(SKILL, "scripts"))
        cls.date, cls.rules, cls.known, cls.errors, cls.warnings = verify.parse_rule_set(cls.paths)
        with open(os.path.join(REFS, "official-sources.json"), encoding="utf-8") as handle:
            cls.source_ids = set(source["id"] for source in json.load(handle)["sources"])

    def test_snapshot_has_a_date_and_no_format_errors(self):
        self.assertRegex(self.date or "", r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(self.errors, [])

    def test_every_rule_group_has_its_own_file_with_at_least_one_entry(self):
        groups = set(rule["group"] for rule in self.rules)
        self.assertEqual(sorted(set(RULE_GROUPS) - groups), [], "rule groups with no entry")
        self.assertEqual(sorted(groups - set(RULE_GROUPS)), [], "rule groups outside R1 to R26")
        index = read(REFS, "rules.md")
        for rule in self.rules:
            expected = "R%02d.md" % int(rule["group"][1:])
            self.assertEqual(rule["file"], expected, "%s sits in the wrong file" % rule["id"])
            self.assertIn("`rules/%s`" % expected, index, "the index does not list " + expected)

    def test_every_quote_cites_a_source_in_the_registry(self):
        for rule in self.rules:
            for quote in rule["quotes"]:
                self.assertIn(quote["source"], self.source_ids, "%s cites an unknown source" % rule["id"])
                self.assertTrue(quote["locator"].strip(), "%s has a quote without a locator" % rule["id"])

    def test_statements_and_notes_use_no_em_dash(self):
        for rule in self.rules:
            for text in [rule["title"], rule["statement"] or ""] + rule["notes"]:
                self.assertNotIn("\u2014", text, "%s uses an em-dash outside a quote" % rule["id"])

    def test_news_watch_has_known_items(self):
        self.assertGreaterEqual(len(self.known), 1)


class CrossReferenceTests(unittest.TestCase):
    def test_rule_ids_in_the_other_files_exist(self):
        for relative in PROSE_FILES:
            # R7 is a rule id. R07, as in rules/R07.md, is part of a file name.
            for found in set(re.findall(r"\bR([1-9]\d*)\b", read(SKILL, relative))):
                self.assertIn("R" + found, RULE_GROUPS, "%s mentions R%s" % (relative, found))

    def test_entry_ids_in_the_other_files_exist(self):
        _date, rules, _known, _errors, _warnings = verify.parse_rule_set(verify.default_rule_paths(
            os.path.join(SKILL, "scripts")))
        entry_ids = set(rule["id"] for rule in rules)
        entry_re = re.compile(r"\bR[1-9]\d*\.\d+\b")
        stale = []
        for relative in PROSE_FILES + ["references/rules.md"]:
            stale += ["%s mentions %s" % (relative, found)
                      for found in sorted(set(entry_re.findall(read(SKILL, relative)))) if found not in entry_ids]
        for rule in rules:
            for text in [rule["statement"] or ""] + rule["notes"]:
                stale += ["%s points to %s" % (rule["id"], found)
                          for found in sorted(set(entry_re.findall(text))) if found not in entry_ids]
        self.assertEqual(stale, [], "ids that are not entries of the snapshot")

    def test_entry_list_in_the_index_is_up_to_date(self):
        index_tool = load(os.path.join(ROOT, "tools", "build_rules_index.py"), "fds_build_rules_index")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                code = index_tool.main(["--check"])
            except SystemExit as stop:
                code = stop.code
        self.assertEqual(code or 0, 0, "run: python3 tools/build_rules_index.py")

    def test_evals_stay_outside_the_skill_folder(self):
        self.assertFalse(os.path.exists(os.path.join(SKILL, "evals")), "test scenarios belong in evals/ at the top")

    def test_source_ids_in_the_other_files_exist(self):
        with open(os.path.join(REFS, "official-sources.json"), encoding="utf-8") as handle:
            source_ids = set(source["id"] for source in json.load(handle)["sources"])
        for relative in PROSE_FILES:
            for found in set(re.findall(r"\bS(\d+)\b", read(SKILL, relative))):
                self.assertIn("S" + found, source_ids, "%s mentions S%s" % (relative, found))

    def test_prose_files_use_no_em_dash(self):
        for relative in PROSE_FILES:
            self.assertNotIn("\u2014", read(SKILL, relative), relative + " uses an em-dash")

    def test_single_file_edition_is_up_to_date(self):
        self.assertTrue(os.path.isfile(bundle.OUT), "run: python3 tools/build_single_file.py")
        self.assertEqual(read(bundle.OUT), bundle.build(), "run: python3 tools/build_single_file.py")

    def test_single_file_preserves_the_evidence_for_each_included_entry(self):
        text = read(bundle.OUT)
        entries = dict(re.findall(r"^\*\*(R\d+\.\d+) (.*?)(?=^\*\*R\d+\.\d+ |^## |^# PART:|\Z)",
                                  text, re.M | re.S))
        paths = verify.default_rule_paths(os.path.join(SKILL, "scripts"))
        _, rules, _, errors, _ = verify.parse_rule_set(paths)
        self.assertFalse(errors)
        for rule in rules:
            if rule["id"] in entries:
                for quote in rule["quotes"]:
                    self.assertIn('> "%s" [%s | %s]' % (quote["text"], quote["source"], quote["locator"]),
                                  entries[rule["id"]], rule["id"])
        method = "\n".join(read(SKILL, p) for p in ["SKILL.md"] + bundle.PARTS_BEFORE_RULES)
        self.assertEqual(set(bundle.ENTRY_RE.findall(method)) - set(entries), set())

    def test_test_scenarios_parse(self):
        with open(os.path.join(ROOT, "evals", "evals.json"), encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual(data["skill_name"], "fast-ds-check")
        self.assertGreaterEqual(len(data["evals"]), 3)
        for item in data["evals"]:
            self.assertTrue(item["prompt"].strip() and item["expected_output"].strip())


class HygieneTests(unittest.TestCase):
    """No personal data in the repository. Scenarios use invented people and figures."""

    PAN_LIKE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
    EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
    HOME_PATH = re.compile(r"/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+/|[A-Z]:\\Users\\")
    ALLOWED_EMAIL_ENDINGS = (".gov.in", ".nic.in")   # addresses printed in official documents

    def test_screen_includes_the_shipped_csv_fixture_and_banner(self):
        checked = {os.path.relpath(path, ROOT) for path in repo_text_files()}
        self.assertIn(os.path.join("evals", "fixtures", "holding-record.csv"), checked)
        self.assertIn(os.path.join("assets", "fast-ds-banner.svg"), checked)

    def test_no_tax_id_email_or_home_folder_path(self):
        problems = []
        for path in repo_text_files():
            text = read(path)
            relative = os.path.relpath(path, ROOT)
            # Failure messages can appear in public CI logs. Withhold identifying filenames and values.
            if any(pattern.search(relative) for pattern in (self.PAN_LIKE, self.EMAIL, self.HOME_PATH)):
                problems.append("A repository filename contains an identifier (path withheld).")
                relative = "[path withheld]"
            if self.PAN_LIKE.search(text):
                problems.append("%s: possible tax identifier" % relative)
            if any(not match.group().lower().endswith(self.ALLOWED_EMAIL_ENDINGS) for match in self.EMAIL.finditer(text)):
                problems.append("%s: private email address" % relative)
            if self.HOME_PATH.search(text):
                problems.append("%s: home folder path" % relative)
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
