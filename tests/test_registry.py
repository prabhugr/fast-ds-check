"""Offline checks on the registry of official sources and on the ids used across the skill.

The registry (references/official-sources.json) tells the fetch script where
the official documents are. These tests make sure it stays well formed, that
every address is an https address on an official government domain, and that
the source ids (S1, S2, ...) and rule ids (R1, R2, ...) used in the skill's
files all exist.

The tests run offline and create no files. Run them from the repository root,
with bytecode caching off so that nothing is left behind:
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
"""

import glob
import io
import json
import os
import re
import subprocess
import sys
import unittest
from urllib.parse import urlsplit

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "fast-ds-check")
REFERENCES = os.path.join(SKILL, "references")
SCRIPTS = os.path.join(SKILL, "scripts")
REGISTRY = os.path.join(REFERENCES, "official-sources.json")
RULE_MAP = os.path.join(REFERENCES, "rule-map.md")
SOURCES_GUIDE = os.path.join(REFERENCES, "official-sources.md")
RULES_SNAPSHOT = os.path.join(REFERENCES, "rules.md")   # the index, which lists every rule group
FETCH_SCRIPT = os.path.join(SCRIPTS, "fetch_sources.py")

# Official publishers only. A host passes when it is one of these or a subdomain of one.
OFFICIAL_DOMAINS = (
    "incometax.gov.in",
    "incometaxindia.gov.in",
    "sansad.in",
    "egazette.gov.in",
    "indiacode.gov.in",
    "pib.gov.in",
    "indiabudget.gov.in",
    "rbi.org.in",
)

SOURCE_ID = re.compile(r"\bS(\d+)\b")
RULE_ID = re.compile(r"\bR([1-9]\d*)\b")   # R7 is a rule id; R07 is part of a file name
RULE_HEADING = re.compile(r"^\*\*R(\d+)\.", re.MULTILINE)


def read(path):
    with io.open(path, encoding="utf-8") as handle:
        return handle.read()


def relative(path):
    return os.path.relpath(path, ROOT)


def skill_markdown():
    """SKILL.md and every markdown file under references/."""
    files = [os.path.join(SKILL, "SKILL.md")] + sorted(glob.glob(os.path.join(REFERENCES, "*.md")))
    return [path for path in files if os.path.isfile(path)]


def is_official(host):
    host = (host or "").lower().rstrip(".")
    return any(host == domain or host.endswith("." + domain) for domain in OFFICIAL_DOMAINS)


class RegistryTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(read(REGISTRY))
        cls.sources = cls.registry["sources"]

    def test_registry_parses_and_lists_sources(self):
        self.assertIsInstance(self.registry, dict)
        self.assertIsInstance(self.sources, list)
        self.assertGreater(len(self.sources), 0)
        for source in self.sources:
            self.assertIsInstance(source, dict)

    def test_ids_are_unique_and_sequential(self):
        ids = [source.get("id") for source in self.sources]
        self.assertEqual(len(ids), len(set(ids)), "duplicate source id")
        self.assertEqual(ids, ["S%d" % number for number in range(1, len(ids) + 1)])

    def test_each_source_has_the_fields_the_skill_relies_on(self):
        for source in self.sources:
            name = source.get("id")
            for field in ("title", "use_for"):
                self.assertIsInstance(source.get(field), str, "%s: %s is missing" % (name, field))
                self.assertTrue(source[field].strip(), "%s: %s is empty" % (name, field))
            self.assertIsInstance(source.get("core"), bool, "%s: core must be true or false" % name)
            if "auto" in source:
                self.assertIsInstance(source["auto"], bool, "%s: auto must be true or false" % name)
            if "kind" in source:
                self.assertIn(source["kind"], ("html", "pdf"), "%s: unknown kind" % name)

    def test_every_address_is_https_on_an_official_domain(self):
        checked = 0
        for source in self.sources:
            addresses = [source.get("url")] + list(source.get("alt_urls") or [])
            for address in [a for a in addresses if a]:
                parts = urlsplit(address)
                self.assertEqual(parts.scheme, "https", "%s: address must use https: %s" % (source["id"], address))
                self.assertTrue(is_official(parts.hostname),
                                "%s: host is not on the list of official domains: %s" % (source["id"], parts.hostname))
                self.assertIsNone(parts.username, "%s: address must not carry a user name" % source["id"])
                self.assertIsNone(parts.port, "%s: address must not name a port" % source["id"])
                checked += 1
        self.assertGreater(checked, 0)

    def test_expected_words_are_short_lists_of_text(self):
        for source in self.sources:
            expected = source.get("expect")
            if expected is None:
                continue
            self.assertIsInstance(expected, list, "%s: expect must be a list" % source["id"])
            self.assertTrue(expected and all(isinstance(w, str) and w.strip() for w in expected),
                            "%s: expect must hold non-empty text" % source["id"])

    def test_official_domain_check_is_strict(self):
        self.assertTrue(is_official("www.incometax.gov.in"))
        self.assertTrue(is_official("INDIACODE.GOV.IN"))
        self.assertFalse(is_official("incometax.gov.in.example.com"))
        self.assertFalse(is_official("notincometax.gov.in"))
        self.assertFalse(is_official("example.com"))
        self.assertFalse(is_official(None))

    def test_every_core_source_has_an_address_or_a_fetch_method(self):
        core = [source for source in self.sources if source.get("core")]
        self.assertGreater(len(core), 0)
        for source in core:
            self.assertTrue(source.get("url") or source.get("fetch"),
                            "%s is core but has neither an address nor a fetch method" % source["id"])

    def test_fetch_methods_exist_in_the_fetch_script(self):
        script = read(FETCH_SCRIPT)
        for source in self.sources:
            method = source.get("fetch")
            if not method:
                continue
            self.assertIn("def fetch_%s(" % method, script,
                          "%s names a fetch method the script does not have: %s" % (source["id"], method))
            if method == "indiacode_act":
                self.assertTrue(source.get("act_id"), "%s needs an act_id" % source["id"])

    def test_paged_sources_are_well_formed(self):
        for source in self.sources:
            pages = source.get("pages")
            if pages is None:
                continue
            self.assertIn("{n}", pages.get("query", ""), "%s: pages.query needs {n}" % source["id"])
            self.assertIsInstance(pages.get("last"), int, "%s: pages.last must be a whole number" % source["id"])
            self.assertGreaterEqual(pages["last"], 1)

    def test_list_option_prints_every_source_without_fetching(self):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        done = subprocess.run([sys.executable, FETCH_SCRIPT, "--list"], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True, env=env, cwd=ROOT)
        self.assertEqual(done.returncode, 0, done.stderr)
        for source in self.sources:
            self.assertRegex(done.stdout, r"(?m)^%s\b" % source["id"])
            if source.get("url"):
                self.assertIn(source["url"], done.stdout)


class CrossReferenceTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.source_ids = {source["id"] for source in json.loads(read(REGISTRY))["sources"]}
        cls.rule_numbers = [int(number) for number in RULE_HEADING.findall(read(RULE_MAP))]
        cls.rule_ids = {"R%d" % number for number in cls.rule_numbers}

    def test_rule_map_and_sources_guide_mention_only_registry_ids(self):
        for path in (RULE_MAP, SOURCES_GUIDE):
            mentioned = {"S" + number for number in SOURCE_ID.findall(read(path))}
            self.assertGreater(len(mentioned), 0, "%s mentions no source id" % relative(path))
            self.assertEqual(sorted(mentioned - self.source_ids), [],
                             "%s mentions source ids that are not in the registry" % relative(path))

    def test_every_markdown_file_mentions_only_registry_ids(self):
        for path in skill_markdown():
            mentioned = {"S" + number for number in SOURCE_ID.findall(read(path))}
            self.assertEqual(sorted(mentioned - self.source_ids), [],
                             "%s mentions source ids that are not in the registry" % relative(path))

    def test_sources_guide_describes_every_source(self):
        mentioned = {"S" + number for number in SOURCE_ID.findall(read(SOURCES_GUIDE))}
        self.assertEqual(sorted(self.source_ids - mentioned), [],
                         "official-sources.md leaves out sources that are in the registry")

    def test_rule_ids_are_unique_and_sequential(self):
        self.assertGreater(len(self.rule_numbers), 0)
        self.assertEqual(self.rule_numbers, list(range(1, len(self.rule_numbers) + 1)))

    def test_markdown_and_helper_scripts_mention_only_rule_ids_in_the_rule_map(self):
        files = skill_markdown() + [os.path.join(SCRIPTS, name) for name in ("due_dates.py", "amounts.py")]
        for path in files:
            mentioned = {"R" + number for number in RULE_ID.findall(read(path))}
            self.assertEqual(sorted(mentioned - self.rule_ids), [],
                             "%s mentions rule ids that the rule map does not define" % relative(path))

    def test_rules_snapshot_has_the_rows_the_helper_scripts_point_to(self):
        if not os.path.isfile(RULES_SNAPSHOT):
            self.skipTest("references/rules.md is not present")
        snapshot = {"R" + number for number in RULE_ID.findall(read(RULES_SNAPSHOT))}
        for name in ("due_dates.py", "amounts.py"):
            pointed_to = {"R" + number for number in RULE_ID.findall(read(os.path.join(SCRIPTS, name)))}
            self.assertGreater(len(pointed_to), 0)
            self.assertEqual(sorted(pointed_to - snapshot), [],
                             "%s points to rule ids that references/rules.md does not have" % name)


if __name__ == "__main__":
    unittest.main()
