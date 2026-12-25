"""Print one blind evaluation prompt or score an assistant's saved JSON response.

  python3 evals/check.py prompt 6
  python3 evals/check.py score 6 /path/to/model-answer.json

Run the prompt in a fresh assistant session with the skill specified in the
prompt. Give it only the prompt text, which includes the synthetic attachments;
the rubric and other cases stay out of that conversation. Save the assistant's
JSON response without the surrounding chat. A zero exit code means every scored
field matched. Read the brief to assess its reasoning and citations separately.
"""

import argparse
import json
from pathlib import Path


FOLDER = Path(__file__).resolve().parent


def prompt(case):
    sections = [
        "Use the FAST-DS skill in skills/fast-ds-check/SKILL.md. "
        "Assess this fictional case as of 25 December 2026, using the supplied "
        "rules snapshot. The attached records are synthetic extracts.",
        case["prompt"],
    ]
    for name in case["files"]:
        sections.append(name + "\n" + (FOLDER / name).read_text(encoding="utf-8"))
    sections.append(
        "Return one JSON object. Explain the finding to the person in plain language under "
        "'brief' and your factual conclusions under the following fields. "
        "Use JSON numbers and booleans when requested.\n"
        + "\n".join(key + ": " + value for key, value in case["fields"].items())
    )
    return "\n\n".join(sections)


def discrepancies(case, answer):
    if not isinstance(answer, dict):
        return ["Response must be a JSON object."]
    issues = []
    if not isinstance(answer.get("brief"), str) or not answer["brief"].strip():
        issues.append("Missing finding summary.")
    for key, accepted in case["accepted"].items():
        if key not in answer:
            issues.append("Missing " + key)
        elif not any(type(answer[key]) is type(item) and answer[key] == item for item in accepted):
            issues.append("%s: received %r, expected one of %r" % (key, answer[key], accepted))
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prompt").add_argument("case", type=int)
    score = commands.add_parser("score")
    score.add_argument("case", type=int)
    score.add_argument("answer", type=Path)
    args = parser.parse_args()
    scenarios = json.loads((FOLDER / "evals.json").read_text(encoding="utf-8"))["evals"]
    case = next((case for case in scenarios if case["id"] == args.case and "accepted" in case), None)
    if case is None:
        parser.error("Choose a scored case: " + ", ".join(str(c["id"]) for c in scenarios if "accepted" in c))
    if args.command == "prompt":
        print(prompt(case))
        return 0
    try:
        answer = json.loads(args.answer.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    issues = discrepancies(case, answer)
    print("FAIL" if issues else "PASS", "case", case["id"], case["name"])
    for issue in issues:
        print("  " + issue)
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
