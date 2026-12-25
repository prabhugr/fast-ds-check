"""Offline checks for the assistant-answer grader; host-model runs are separate."""

import importlib.util
import json
from pathlib import Path
import unittest


FOLDER = Path(__file__).resolve().parents[1] / "evals"
SPEC = importlib.util.spec_from_file_location("fast_ds_eval", FOLDER / "check.py")
grader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(grader)
scenarios = json.loads((FOLDER / "evals.json").read_text(encoding="utf-8"))["evals"]


class EvaluationAnswerTests(unittest.TestCase):
    def test_scored_cases_publish_inputs_without_rubrics(self):
        for case in scenarios:
            if "accepted" not in case:
                continue
            with self.subTest(case=case["name"]):
                self.assertEqual(set(case["fields"]), set(case["accepted"]))
                text = grader.prompt(case)
                self.assertIn(case["prompt"], text)
                self.assertNotIn(case["expected_output"], text)
                for name in case["files"]:
                    self.assertIn((FOLDER / name).read_text(encoding="utf-8"), text)

    def test_incorrect_amount_or_conclusion_fails_the_grader(self):
        case = next(case for case in scenarios if case["name"] == "explained-account-credited-interest")
        answer = {field: choices[0] for field, choices in case["accepted"].items()}
        answer["brief"] = "Synthetic grader control."
        self.assertEqual(grader.discrepancies(case, answer), [])
        for key, wrong in (("omitted_interest_usd", 500), ("whole_principal_category_a", True),
                           ("scheme_fee_due_on_revision", 0)):
            with self.subTest(key=key):
                self.assertTrue(grader.discrepancies(case, dict(answer, **{key: wrong})))
        self.assertTrue(grader.discrepancies(case, {}))
        self.assertTrue(grader.discrepancies(case, "ANOTHER ROUTE MAY COVER IT"))
