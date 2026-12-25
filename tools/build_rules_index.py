#!/usr/bin/env python3
"""Rebuild the list of entries at the end of references/rules.md.

The rules sit in one file per rule group under references/rules/. The index file,
references/rules.md, ends with a list of every entry by id and title, so that an
assistant can see what exists before it opens a group file. This script writes that
list between two marker lines and leaves the rest of the index as it is.

    python3 tools/build_rules_index.py           rewrite the list
    python3 tools/build_rules_index.py --check   exit 1 if the list is out of date

Run it after adding, removing or renaming an entry. Standard library only.
"""

import argparse
import importlib.util
import os
import re
import sys

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "fast-ds-check")
INDEX = os.path.join(SKILL, "references", "rules.md")
RULES_FOLDER = os.path.join(SKILL, "references", "rules")
BEGIN = "<!-- BEGIN ENTRY LIST: written by tools/build_rules_index.py. Edit the group files and rebuild. -->"
END = "<!-- END ENTRY LIST -->"
CORE_RE = re.compile(r"^-\s+Core:\s*(.*\S)\s*$", re.M)


def load_parser():
    """The rules parser lives in the skill's own check script. Reuse it so both read one format."""
    path = os.path.join(SKILL, "scripts", "verify_rules.py")
    spec = importlib.util.spec_from_file_location("fds_verify_rules_for_index", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def core_ids(index_text):
    """Entry ids named on the 'Core:' lines of the index."""
    ids = []
    for line in CORE_RE.findall(index_text):
        ids.extend(part.strip() for part in line.split(",") if part.strip())
    return ids


def entry_list(parser, core):
    _date, rules, _known, errors, _warnings = parser.parse_rule_set([RULES_FOLDER])
    if errors:
        raise SystemExit("Cannot build the entry list. Format errors: %s" % "; ".join(errors))
    unknown = sorted(set(core) - set(rule["id"] for rule in rules))
    if unknown:
        raise SystemExit("The index names core entries that do not exist: %s" % ", ".join(unknown))
    lines, group = [], None
    for rule in rules:
        if rule["group"] != group:
            group = rule["group"]
            if lines:
                lines.append("")
            lines.append("### %s. %s (`rules/%s`)" % (group, rule["group_title"], rule["file"]))
            lines.append("")
        mark = " (core)" if rule["id"] in core else ""
        lines.append("- %s %s%s" % (rule["id"], rule["title"], mark))
    return "\n".join(lines) + "\n", len(rules)


def rebuild(index_text, parser):
    if BEGIN not in index_text or END not in index_text:
        raise SystemExit("references/rules.md has no entry-list markers. Add these two lines at the end:\n%s\n%s" % (BEGIN, END))
    head, rest = index_text.split(BEGIN, 1)
    _old, tail = rest.split(END, 1)
    listing, count = entry_list(parser, set(core_ids(head)))
    return head + BEGIN + "\n\n" + listing + "\n" + END + tail, count


def main(argv=None):
    parser = argparse.ArgumentParser(description="Rebuild the entry list in references/rules.md from the group files.")
    parser.add_argument("--check", action="store_true", help="do not write; exit 1 if the list is out of date")
    args = parser.parse_args(argv)
    with open(INDEX, encoding="utf-8") as handle:
        current = handle.read()
    text, count = rebuild(current, load_parser())
    if args.check:
        if text != current:
            print("The entry list in references/rules.md is out of date. Run: python3 tools/build_rules_index.py", file=sys.stderr)
            return 1
        print("The entry list in references/rules.md is up to date (%d entries)." % count)
        return 0
    with open(INDEX, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("Wrote the entry list in references/rules.md (%d entries)." % count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
