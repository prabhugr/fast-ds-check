# FAST-DS check: instructions for AI assistants

FAST-DS Check helps a person compare their foreign holdings and income with their filed Indian returns and understand whether a disclosure under FAST-DS may be relevant. The official name is the Foreign Assets of Small Taxpayers - Disclosure Scheme, 2026. The e-filing portal also calls it FADS 2026.

## When a person asks for help

Use the skill when someone asks whether they need to file under FAST-DS, or asks about foreign assets or foreign income left out of an Indian income tax return, Schedule FA gaps, Form 1 of the scheme, or a foreign-asset message from the tax department.

1. Read `skills/fast-ds-check/SKILL.md` in full and follow it.
2. Read the files it points to under `skills/fast-ds-check/references/` at the steps where it says to.
3. Run the helper scripts under `skills/fast-ds-check/scripts/` when your environment allows it. Each one explains itself with `--help`. The skill also works without them.

The person's tax documents are private. Keep them out of this repository, out of commits and out of any issue or pull request.

## When you work on the repository itself

- Rules live in one place: the group files in `skills/fast-ds-check/references/rules/`, indexed by `skills/fast-ds-check/references/rules.md`. Every entry needs an exact quote from an official document and must pass `skills/fast-ds-check/scripts/verify_rules.py` against freshly fetched sources.
- The other skill files refer to rules by id, such as R7 or R7.2, and carry no dates, amounts or limits of the scheme.
- Official sources only. The registry is `skills/fast-ds-check/references/official-sources.json`.
- No personal data anywhere. Test scenarios use invented people and invented figures.
- After changing a rule entry, rebuild the entry list: `python3 tools/build_rules_index.py`.
- After changing any skill file, rebuild the single-file guide: `python3 tools/build_single_file.py`.
- Run the tests before you finish: `python3 -m unittest discover -s tests -v`.
