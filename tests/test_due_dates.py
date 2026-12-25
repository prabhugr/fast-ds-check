"""Offline tests for skills/fast-ds-check/scripts/due_dates.py.

Every figure here is artificial. The periods, rates and dates were chosen to
exercise the arithmetic and have nothing to do with the scheme's own figures.
Those live in the rules snapshot under references/ and reach the script only as arguments.

The tests run offline, call main() in-process or as a plain subprocess, and
create no files. Run them from the repository root, with bytecode caching off
so that nothing is left behind:
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
"""

import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import unittest
from datetime import date, datetime, timezone

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "fast-ds-check", "scripts", "due_dates.py")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


due = load(SCRIPT, "fds_due_dates")


def run(*argv):
    """Call main() in-process. Returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = due.main([str(item) for item in argv])
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


def run_json(*argv):
    code, out, err = run(*(list(argv) + ["--json"]))
    if code != 0:
        raise AssertionError("exit %s: %s" % (code, err))
    return json.loads(out)


# An artificial timeline: 3 months for the order, 5 months to pay, 3 further
# months, 7 percent a month. The further period ends on a leap day.
BASE = [
    "schedule",
    "--form1-date", "2031-05-10",
    "--order-months", "3", "--order-anchor", "end-of-month",
    "--pay-months", "5", "--pay-anchor", "end-of-month",
    "--further-months", "3",
    "--interest-percent-per-month", "7",
    "--part-month", "counts-as-full",
]
ORDER = ["--form2-date", "2031-06-22"]
TODAY = ["--today", "2031-11-20"]


def swap(args, flag, value):
    """Copy args with the value after flag replaced."""
    args = list(args)
    args[args.index(flag) + 1] = value
    return args


class MonthArithmeticTest(unittest.TestCase):

    def test_same_day_keeps_the_day_of_the_month(self):
        self.assertEqual(due.add_months_same_day(date(2031, 3, 15), 2), date(2031, 5, 15))
        self.assertEqual(due.add_months_same_day(date(2031, 3, 15), 0), date(2031, 3, 15))

    def test_same_day_falls_back_to_the_last_day_of_a_shorter_month(self):
        self.assertEqual(due.add_months_same_day(date(2031, 1, 31), 1), date(2031, 2, 28))
        self.assertEqual(due.add_months_same_day(date(2031, 8, 31), 1), date(2031, 9, 30))
        self.assertEqual(due.add_months_same_day(date(2031, 11, 30), 3), date(2032, 2, 29))

    def test_same_day_in_leap_and_non_leap_years(self):
        self.assertEqual(due.add_months_same_day(date(2032, 1, 31), 1), date(2032, 2, 29))
        self.assertEqual(due.add_months_same_day(date(2100, 1, 31), 1), date(2100, 2, 28))
        self.assertEqual(due.add_months_same_day(date(2032, 2, 29), 12), date(2033, 2, 28))

    def test_same_day_crosses_year_ends(self):
        self.assertEqual(due.add_months_same_day(date(2031, 11, 15), 3), date(2032, 2, 15))
        self.assertEqual(due.add_months_same_day(date(2031, 11, 15), 14), date(2033, 1, 15))
        self.assertEqual(due.add_months_same_day(date(2031, 12, 15), 1), date(2032, 1, 15))

    def test_month_end_lands_on_the_last_day(self):
        self.assertEqual(due.add_months_month_end(date(2031, 4, 10), 0), date(2031, 4, 30))
        self.assertEqual(due.add_months_month_end(date(2031, 4, 10), 3), date(2031, 7, 31))
        self.assertEqual(due.add_months_month_end(date(2031, 4, 30), 3), date(2031, 7, 31))
        self.assertEqual(due.add_months_month_end(date(2031, 12, 1), 5), date(2032, 5, 31))

    def test_month_end_in_leap_and_non_leap_years(self):
        self.assertEqual(due.add_months_month_end(date(2031, 11, 22), 3), date(2032, 2, 29))
        self.assertEqual(due.add_months_month_end(date(2030, 11, 22), 3), date(2031, 2, 28))
        self.assertEqual(due.add_months_month_end(date(2099, 11, 5), 3), date(2100, 2, 28))

    def test_end_of_month(self):
        self.assertEqual(due.end_of_month(date(2032, 2, 3)), date(2032, 2, 29))
        self.assertEqual(due.end_of_month(date(2031, 12, 31)), date(2031, 12, 31))


class AnchorTest(unittest.TestCase):

    def test_the_two_anchors_give_different_last_days(self):
        event = date(2031, 5, 10)
        from_event, _ = due.period_end(event, 3, due.EVENT_DATE, "the event")
        from_month_end, _ = due.period_end(event, 3, due.END_OF_MONTH, "the event")
        self.assertEqual(from_event, date(2031, 8, 10))
        self.assertEqual(from_month_end, date(2031, 8, 31))

    def test_the_working_names_the_dates_it_used(self):
        _, working = due.period_end(date(2031, 5, 10), 3, due.END_OF_MONTH, "the event")
        self.assertIn("2031-05-31", working)
        self.assertIn("2031-08-31", working)
        self.assertIn("month end to month end", working)
        _, working = due.period_end(date(2031, 5, 10), 3, due.EVENT_DATE, "the event")
        self.assertIn("same day of the month", working)

    def test_an_event_on_the_last_day_of_a_month(self):
        event = date(2031, 6, 30)
        self.assertEqual(due.period_end(event, 2, due.END_OF_MONTH, "x")[0], date(2031, 8, 31))
        self.assertEqual(due.period_end(event, 2, due.EVENT_DATE, "x")[0], date(2031, 8, 30))


class DelayCountTest(unittest.TestCase):
    """count_delay returns (months charged, completed months, part month left over)."""

    LAST = date(2031, 11, 30)

    def count(self, paid, how, anchor=None, last=None):
        return due.count_delay(last or self.LAST, paid, anchor or due.END_OF_MONTH, how, 3)

    def test_no_delay_on_or_before_the_last_day(self):
        self.assertEqual(self.count(date(2031, 11, 30), due.PART_FULL), (0, 0, False))
        self.assertEqual(self.count(date(2031, 11, 1), due.PART_IGNORED), (0, 0, False))

    def test_a_part_month_counts_as_full_or_is_ignored(self):
        paid = date(2031, 12, 17)
        self.assertEqual(self.count(paid, due.PART_FULL), (1, 0, True))
        self.assertEqual(self.count(paid, due.PART_IGNORED), (0, 0, True))

    def test_a_whole_month_is_charged_either_way(self):
        paid = date(2031, 12, 31)
        self.assertEqual(self.count(paid, due.PART_FULL), (1, 1, False))
        self.assertEqual(self.count(paid, due.PART_IGNORED), (1, 1, False))

    def test_one_day_into_the_second_month(self):
        paid = date(2032, 1, 1)
        self.assertEqual(self.count(paid, due.PART_FULL), (2, 1, True))
        self.assertEqual(self.count(paid, due.PART_IGNORED), (1, 1, True))

    def test_delay_ending_on_a_leap_day(self):
        self.assertEqual(self.count(date(2032, 2, 29), due.PART_FULL), (3, 3, False))
        self.assertEqual(self.count(date(2032, 2, 28), due.PART_FULL), (3, 2, True))

    def test_delay_counted_from_a_day_inside_a_month(self):
        last = date(2031, 11, 22)
        exact = self.count(date(2031, 12, 22), due.PART_FULL, due.EVENT_DATE, last)
        after = self.count(date(2031, 12, 23), due.PART_FULL, due.EVENT_DATE, last)
        self.assertEqual(exact, (1, 1, False))
        self.assertEqual(after, (2, 1, True))


class ScheduleTest(unittest.TestCase):

    def test_dates_when_the_order_date_is_known(self):
        result = run_json(*(BASE + ORDER + TODAY))
        self.assertEqual(result["order"]["latest_date"], "2031-08-31")
        self.assertEqual(len(result["cases"]), 1)
        case = result["cases"][0]
        self.assertEqual(case["name"], "actual")
        self.assertEqual(case["normal_last_date"], "2031-11-30")
        self.assertEqual(case["outer_limit"], "2032-02-29")

    def test_days_left_are_counted_from_today(self):
        result = run_json(*(BASE + ORDER + TODAY))
        case = result["cases"][0]
        today = date(2031, 11, 20)
        self.assertEqual(case["normal_days_left"], (date(2031, 11, 30) - today).days)
        self.assertEqual(case["outer_days_left"], (date(2032, 2, 29) - today).days)
        self.assertEqual(result["order"]["days_left"], (date(2031, 8, 31) - today).days)
        self.assertLess(result["order"]["days_left"], 0)
        self.assertEqual(result["inputs"]["today_source"], "argument")

    def test_event_date_anchors(self):
        args = swap(swap(BASE, "--order-anchor", "event-date"), "--pay-anchor", "event-date")
        result = run_json(*(args + ORDER + TODAY))
        self.assertEqual(result["order"]["latest_date"], "2031-08-10")
        case = result["cases"][0]
        self.assertEqual(case["normal_last_date"], "2031-11-22")
        self.assertEqual(case["outer_limit"], "2032-02-22")

    def test_payment_in_the_normal_period(self):
        result = run_json(*(BASE + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2031-11-30"]))
        payment = result["cases"][0]["payment"]
        self.assertEqual(payment["position"], "normal-period")
        self.assertEqual(payment["months_charged"], 0)
        self.assertEqual(payment["interest"], "0.00")
        self.assertEqual(payment["total_with_interest"], "1000.00")

    def test_payment_in_the_further_period_charges_interest(self):
        result = run_json(*(BASE + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2031-12-17"]))
        payment = result["cases"][0]["payment"]
        self.assertEqual(payment["position"], "further-period")
        self.assertEqual(payment["months_charged"], 1)
        self.assertEqual(payment["interest"], "70.00")
        self.assertEqual(payment["total_with_interest"], "1070.00")
        self.assertIn("1000.00 x 7 / 100 x 1 month(s) = 70.00", payment["interest_working"])

    def test_the_part_month_flag_changes_the_months_charged(self):
        args = swap(BASE, "--part-month", "ignored")
        result = run_json(*(args + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2031-12-17"]))
        payment = result["cases"][0]["payment"]
        self.assertEqual(payment["position"], "further-period")
        self.assertEqual(payment["months_charged"], 0)
        self.assertEqual(payment["interest"], "0.00")
        later = run_json(*(args + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2032-01-01"]))
        self.assertEqual(later["cases"][0]["payment"]["months_charged"], 1)
        full = run_json(*(BASE + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2032-01-01"]))
        self.assertEqual(full["cases"][0]["payment"]["months_charged"], 2)
        self.assertEqual(full["cases"][0]["payment"]["interest"], "140.00")

    def test_payment_on_the_outer_limit_and_after_it(self):
        on_limit = run_json(*(BASE + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2032-02-29"]))
        payment = on_limit["cases"][0]["payment"]
        self.assertEqual(payment["position"], "further-period")
        self.assertEqual(payment["months_charged"], 3)
        self.assertEqual(payment["interest"], "210.00")
        after = run_json(*(BASE + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2032-03-01"]))
        payment = after["cases"][0]["payment"]
        self.assertEqual(payment["position"], "after-outer-limit")
        self.assertNotIn("interest", payment)
        self.assertIn("R14", payment["summary"])

    def test_interest_uses_exact_decimals_and_rounds_half_up(self):
        args = swap(BASE, "--interest-percent-per-month", "7.5")
        result = run_json(*(args + ORDER + TODAY + ["--amount", "999.99", "--pay-date", "2032-01-15"]))
        payment = result["cases"][0]["payment"]
        self.assertEqual(payment["months_charged"], 2)
        self.assertEqual(payment["interest"], "150.00")  # 149.9985 rounded half up
        self.assertEqual(payment["total_with_interest"], "1149.99")

    def test_no_further_period(self):
        args = swap(BASE, "--further-months", "0")
        result = run_json(*(args + ORDER + TODAY + ["--pay-date", "2031-12-01"]))
        case = result["cases"][0]
        self.assertEqual(case["outer_limit"], case["normal_last_date"])
        self.assertEqual(case["payment"]["position"], "after-outer-limit")

    def test_without_an_order_date_two_cases_are_shown(self):
        result = run_json(*(BASE + ["--today", "2031-05-12"]))
        names = [case["name"] for case in result["cases"]]
        self.assertEqual(names, ["earliest", "latest"])
        earliest, latest = result["cases"]
        self.assertEqual(earliest["form2_date"], "2031-05-12")
        self.assertEqual(earliest["normal_last_date"], "2031-10-31")
        self.assertEqual(earliest["outer_limit"], "2032-01-31")
        self.assertEqual(latest["form2_date"], "2031-08-31")
        self.assertEqual(latest["normal_last_date"], "2032-01-31")
        self.assertEqual(latest["outer_limit"], "2032-04-30")
        self.assertTrue(any("earliest case" in note for note in result["notes"]))

    def test_a_planned_form1_date_in_the_future(self):
        result = run_json(*(BASE + ["--today", "2031-04-01"]))
        self.assertEqual(result["cases"][0]["form2_date"], "2031-05-10")

    def test_cases_that_agree_are_flagged(self):
        args = swap(BASE, "--order-months", "0")
        result = run_json(*(args + ["--today", "2031-05-12"]))
        self.assertEqual(result["cases"][0]["normal_last_date"], result["cases"][1]["normal_last_date"])
        self.assertTrue(any("same payment dates" in note for note in result["notes"]))

    def test_an_overdue_order_gives_one_case_and_a_note(self):
        result = run_json(*(BASE + ["--today", "2031-09-15"]))
        self.assertEqual(len(result["cases"]), 1)
        self.assertEqual(result["cases"][0]["form2_date"], "2031-09-15")
        self.assertTrue(any("has passed" in note for note in result["notes"]))

    def test_an_intended_payment_is_placed_in_each_case(self):
        result = run_json(*(BASE + ["--today", "2031-05-12", "--amount", "1000", "--pay-date", "2031-11-15"]))
        earliest, latest = result["cases"]
        self.assertEqual(earliest["payment"]["position"], "further-period")
        self.assertEqual(earliest["payment"]["interest"], "70.00")
        self.assertEqual(latest["payment"]["position"], "normal-period")
        early = run_json(*(BASE + ["--today", "2031-05-12", "--pay-date", "2031-07-01"]))
        self.assertEqual(early["cases"][0]["payment"]["position"], "normal-period")
        self.assertEqual(early["cases"][1]["payment"]["position"], "before-order")

    def test_an_order_later_than_its_own_period_is_noted(self):
        result = run_json(*(BASE + ["--form2-date", "2031-09-05"] + TODAY))
        self.assertTrue(any("later than the latest date computed for the order" in note for note in result["notes"]))

    def test_the_intimation_date_follows_the_argument(self):
        outer = run_json(*(BASE + ORDER + TODAY + ["--intimation-by", "outer-limit"]))
        normal = run_json(*(BASE + ORDER + TODAY + ["--intimation-by", "normal-last-date"]))
        absent = run_json(*(BASE + ORDER + TODAY))
        self.assertEqual(outer["cases"][0]["intimation_latest_date"], "2032-02-29")
        self.assertEqual(normal["cases"][0]["intimation_latest_date"], "2031-11-30")
        self.assertNotIn("intimation_latest_date", absent["cases"][0])

    def test_the_certificate_step(self):
        extra = ["--form3-date", "2031-12-05", "--certificate-months", "4", "--certificate-anchor", "end-of-month"]
        result = run_json(*(BASE + ORDER + TODAY + extra))
        self.assertEqual(result["certificate"]["latest_date"], "2032-04-30")
        self.assertIn("earlier amounts and dates", " ".join(result["notes"]))
        by_event = run_json(*(BASE + ORDER + TODAY + swap(extra, "--certificate-anchor", "event-date")))
        self.assertEqual(by_event["certificate"]["latest_date"], "2032-04-05")
        self.assertIsNone(run_json(*(BASE + ORDER + TODAY))["certificate"])

    def test_form3_can_report_the_final_instalment_on_its_payment_day(self):
        # An earlier instalment was paid on time. Only the outstanding part earns interest.
        args = BASE + ORDER + TODAY + ["--amount", "200", "--pay-date", "2031-12-05",
                                      "--form3-date", "2031-12-05", "--certificate-months", "4",
                                      "--certificate-anchor", "end-of-month"]
        result = run_json(*args)
        self.assertEqual(result["cases"][0]["payment"]["interest"], "14.00")
        self.assertEqual(result["certificate"]["latest_date"], "2032-04-30")
        same_day = run_json(*swap(swap(args, "--pay-date", ORDER[1]), "--form3-date", ORDER[1]))
        self.assertEqual(same_day["cases"][0]["payment"]["position"], "normal-period")

    def test_instalments_accrue_interest_on_the_principal_paid_on_each_date(self):
        args = BASE + ORDER + TODAY + [
            "--amount", "1200",
            "--instalment", "2032-01-04=400", "--instalment", "2031-11-30=200",
            "--instalment", "2031-12-03=600",
            "--form3-date", "2032-01-04", "--certificate-months", "4", "--certificate-anchor", "end-of-month"]
        result = run_json(*args)
        case = result["cases"][0]
        self.assertEqual([payment["interest"] for payment in case["instalments"]], ["0.00", "42.00", "56.00"])
        self.assertEqual(case["instalment_interest_total"], "98.00")
        self.assertEqual(result["certificate"]["latest_date"], "2032-05-31")
        self.assertIn("98.00", run(*args)[1])

    def test_whole_month_interest_does_not_depend_on_how_payments_are_split(self):
        args = BASE + ORDER + TODAY + ["--amount", "0.30"]
        split = ["--instalment", "2031-12-03=0.10", "--instalment", "2031-12-03=0.10",
                 "--instalment", "2031-12-17=0.10"]
        parts = run_json(*(args + split))
        payments = parts["cases"][0]["instalments"]
        self.assertEqual([payment["interest_before_rounding"] for payment in payments], ["0.007"] * 3)
        self.assertEqual([payment["interest"] for payment in payments], ["0.01"] * 3)
        single = run_json(*(args + ["--pay-date", "2031-12-17"]))
        self.assertEqual(parts["cases"][0]["instalment_interest_total"], "0.02")
        self.assertEqual(parts["cases"][0]["instalment_interest_total"], single["cases"][0]["payment"]["interest"])
        self.assertIn("gives no rounding method", " ".join(parts["notes"]))

    def test_incomplete_instalments_cannot_support_a_certificate(self):
        args = BASE + ORDER + TODAY + ["--amount", "1000", "--instalment", "2031-12-03=600",
                                      "--form3-date", "2031-12-04", "--certificate-months", "4",
                                      "--certificate-anchor", "end-of-month"]
        result = run_json(*args)
        self.assertIsNone(result["certificate"])
        self.assertIn("400.00", " ".join(result["notes"]))
        self.assertEqual(result["cases"][0]["instalment_interest_total"], "42.00")

    def test_no_certificate_projection_for_late_payment_or_intimation(self):
        cert = ["--form3-date", "2032-03-02", "--certificate-months", "4", "--certificate-anchor", "end-of-month"]
        for payment_args, reason in [
            (["--amount", "1000", "--pay-date", "2032-03-01"], "after the payment outer limit"),
            (["--amount", "1000", "--instalment", "2032-03-01=1000"], "after the payment outer limit"),
            (["--amount", "1000", "--pay-date", "2032-02-29"], "after its computed deadline"),
            ([], "after its computed deadline"),
        ]:
            with self.subTest(payment=payment_args):
                result = run_json(*(BASE + ORDER + TODAY + cert + payment_args))
                self.assertIsNone(result["certificate"])
                self.assertIn(reason, " ".join(result["notes"]))
                self.assertNotIn("instalment_interest_total", result["cases"][0])
        # The last day of the further period is still in time.
        at_deadline = run_json(*(BASE + ORDER + TODAY + swap(cert, "--form3-date", "2032-02-29")
                                + ["--pay-date", "2032-02-29"]))
        self.assertEqual(at_deadline["certificate"]["latest_date"], "2032-06-30")

    def test_form3_without_actual_form2_date_does_not_forecast_a_certificate(self):
        cert = ["--form3-date", "2032-02-29", "--certificate-months", "4", "--certificate-anchor", "end-of-month"]
        result = run_json(*(BASE + TODAY + cert))
        self.assertIsNone(result["certificate"])
        self.assertEqual(result["cases"], [])
        self.assertIn("receipt date", " ".join(result["notes"]))

    def test_text_output_shows_inputs_working_and_the_closing_note(self):
        code, out, _ = run(*(BASE + ORDER + TODAY + ["--amount", "1000", "--pay-date", "2031-12-17"]))
        self.assertEqual(code, 0)
        for expected in ("Inputs", "2031-05-10", "within 3 month(s)", "within 5 month(s)", "7 percent",
                         "a part of a month counts as a full month", "2031-08-31", "2031-11-30", "2032-02-29",
                         "month end to month end", "1000.00 x 7 / 100 x 1 month(s) = 70.00", "1070.00",
                         "calendar computations", "prevails", "slow on a last day"):
            self.assertIn(expected, out)

    def test_today_defaults_to_the_system_clock(self):
        result = run_json(*(BASE + ORDER))
        self.assertEqual(result["inputs"]["today_source"], "system clock")
        self.assertRegex(result["inputs"]["today_india"], r"^\d{4}-\d{2}-\d{2}$")


class ScheduleBadInputTest(unittest.TestCase):

    def assert_rejected(self, args, needle=None):
        code, out, err = run(*args)
        self.assertEqual(code, 2, "expected exit code 2, got %r" % (code,))
        self.assertEqual(out, "")
        if needle:
            self.assertIn(needle, err)

    def test_date_in_the_wrong_format(self):
        self.assert_rejected(swap(BASE, "--form1-date", "10-05-2031"), "YYYY-MM-DD")

    def test_date_that_does_not_exist(self):
        self.assert_rejected(swap(BASE, "--form1-date", "2031-02-30"), "YYYY-MM-DD")
        self.assert_rejected(BASE + ["--today", "2031-13-01"], "YYYY-MM-DD")

    def test_months_must_be_whole_and_not_negative(self):
        self.assert_rejected(swap(BASE, "--order-months", "1.5"), "whole number")
        self.assert_rejected(swap(BASE, "--pay-months", "-1"))
        self.assert_rejected(swap(BASE, "--further-months", "two"), "whole number")

    def test_interest_and_amount_must_be_plain_numbers(self):
        self.assert_rejected(swap(BASE, "--interest-percent-per-month", "seven"), "plain number")
        self.assert_rejected(BASE + ["--amount", "-5"])
        self.assert_rejected(BASE + ["--amount", "1e3"], "plain number")

    def test_unknown_anchor_or_part_month_choice(self):
        self.assert_rejected(swap(BASE, "--order-anchor", "start-of-month"), "invalid choice")
        self.assert_rejected(swap(BASE, "--part-month", "rounded"), "invalid choice")

    def test_dates_out_of_order(self):
        self.assert_rejected(BASE + ["--form2-date", "2031-05-09"], "before --form1-date")
        self.assert_rejected(BASE + ["--pay-date", "2031-05-01"], "before --form1-date")
        self.assert_rejected(BASE + ORDER + ["--pay-date", "2031-06-01"], "before --form2-date")

    def test_intimation_cannot_precede_its_order_or_payment(self):
        cert = ["--form3-date", "2031-06-20", "--certificate-months", "4", "--certificate-anchor", "end-of-month"]
        self.assert_rejected(BASE + ORDER + cert, "before --form2-date")
        self.assert_rejected(BASE + cert + ["--pay-date", "2031-06-21"], "before --pay-date")
        self.assert_rejected(BASE + ORDER + swap(cert, "--form3-date", "2031-06-23")
                             + ["--pay-date", "2031-06-24"], "before --pay-date")

    def test_instalments_reconcile_to_form2_and_form3(self):
        part = ["--instalment", "2031-12-03=100"]
        self.assert_rejected(BASE + ORDER + part, "total principal")
        self.assert_rejected(BASE + ORDER + ["--amount", "80"] + part, "exceeds")
        self.assert_rejected(BASE + ORDER + part + ["--pay-date", "2031-12-01"], "not allowed")
        for value in ("2031-12-03", "2031-12-03=0", "2031-12-03=-100", "2031-02-30=100",
                      "2031-06-01=100", "2031-12-03=100,1"):
            with self.subTest(value=value):
                self.assert_rejected(BASE + ORDER + ["--amount", "100", "--instalment", value])
        self.assert_rejected(BASE + ORDER + part + ["--amount", "100", "--form3-date", "2031-12-02",
                             "--certificate-months", "4", "--certificate-anchor", "end-of-month"], "final --instalment")

    def test_every_period_and_rate_is_required(self):
        for flag in ("--form1-date", "--order-months", "--order-anchor", "--pay-months", "--pay-anchor",
                     "--further-months", "--interest-percent-per-month", "--part-month"):
            args = list(BASE)
            position = args.index(flag)
            del args[position:position + 2]
            self.assert_rejected(args, flag)

    def test_certificate_arguments_go_together(self):
        self.assert_rejected(BASE + ORDER + ["--form3-date", "2031-12-05"], "go together")
        self.assert_rejected(BASE + ORDER + ["--certificate-months", "4"], "go together")

    def test_a_subcommand_is_required(self):
        self.assert_rejected([])


class TodayTest(unittest.TestCase):

    def test_india_date_changes_at_half_past_six_in_the_evening_utc(self):
        before = datetime(2031, 3, 1, 18, 29, 59, tzinfo=timezone.utc)
        after = datetime(2031, 3, 1, 18, 30, 0, tzinfo=timezone.utc)
        self.assertEqual(due.india_today(before)[0], date(2031, 3, 1))
        self.assertEqual(due.india_today(after)[0], date(2031, 3, 2))

    def test_india_date_across_a_year_end_and_a_leap_day(self):
        year_end = datetime(2031, 12, 31, 20, 0, 0, tzinfo=timezone.utc)
        leap = datetime(2032, 2, 28, 19, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(due.india_today(year_end)[0], date(2032, 1, 1))
        self.assertEqual(due.india_today(leap)[0], date(2032, 2, 29))

    def test_morning_in_utc_is_the_same_day_in_india(self):
        moment = datetime(2031, 7, 4, 0, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(due.india_today(moment)[0], date(2031, 7, 4))

    def test_command_prints_the_date_on_the_first_line(self):
        code, out, _ = run("today")
        self.assertEqual(code, 0)
        self.assertRegex(out.splitlines()[0], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIn("UTC+05:30", out)

    def test_command_json(self):
        result = run_json("today")
        self.assertRegex(result["india_date"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertRegex(result["derived_from_utc"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
        self.assertEqual(result["utc_offset"], "+05:30")
        expected = due.india_today()[0]
        self.assertLessEqual(abs((date.fromisoformat(result["india_date"]) - expected).days), 1)


class WindowTest(unittest.TestCase):

    def test_open_with_days_left(self):
        result = run_json("window", "--closing-date", "2031-09-30", "--today", "2031-09-20")
        self.assertEqual(result["status"], "open")
        self.assertEqual(result["days_to_closing"], 10)
        self.assertIn("10 day(s) left", result["summary"])

    def test_the_closing_date_itself_is_open(self):
        result = run_json("window", "--closing-date", "2031-09-30", "--today", "2031-09-30")
        self.assertEqual(result["status"], "open")
        self.assertEqual(result["days_to_closing"], 0)
        self.assertIn("Today is the closing date", result["summary"])

    def test_closed_after_the_closing_date(self):
        result = run_json("window", "--closing-date", "2031-09-30", "--today", "2031-10-03")
        self.assertEqual(result["status"], "closed")
        self.assertEqual(result["days_to_closing"], -3)
        self.assertIn("passed 3 day(s) ago", result["summary"])

    def test_not_yet_open(self):
        result = run_json("window", "--opening-date", "2031-06-01", "--closing-date", "2031-09-30",
                          "--today", "2031-05-20")
        self.assertEqual(result["status"], "not-yet-open")
        self.assertIn("12 day(s)", result["summary"])

    def test_text_output_points_back_to_the_rules_sheet(self):
        code, out, _ = run("window", "--closing-date", "2031-09-30", "--today", "2031-09-20")
        self.assertEqual(code, 0)
        self.assertIn("R1", out)
        self.assertIn("later notification", out)

    def test_bad_input(self):
        self.assertEqual(run("window", "--today", "2031-09-20")[0], 2)
        self.assertEqual(run("window", "--closing-date", "30 Sep")[0], 2)
        self.assertEqual(run("window", "--opening-date", "2031-10-01", "--closing-date", "2031-09-30")[0], 2)


class CommandLineTest(unittest.TestCase):

    def invoke(self, *argv):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, SCRIPT] + list(argv), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, env=env)

    def test_exit_codes(self):
        good = self.invoke(*(BASE + ORDER + TODAY + ["--json"]))
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertEqual(json.loads(good.stdout)["cases"][0]["outer_limit"], "2032-02-29")
        bad = self.invoke("schedule", "--form1-date", "2031-05-10")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("required", bad.stderr)

    def test_help_names_the_rule_ids_that_supply_each_figure(self):
        schedule = self.invoke("schedule", "--help")
        self.assertEqual(schedule.returncode, 0)
        for flag in ("--order-months", "--order-anchor", "--pay-months", "--pay-anchor", "--further-months",
                     "--interest-percent-per-month", "--part-month"):
            self.assertIn(flag, schedule.stdout)
        self.assertGreaterEqual(schedule.stdout.count("R14"), 8)
        window = self.invoke("window", "--help")
        self.assertIn("R1:", window.stdout)


class NoFiguresTest(unittest.TestCase):
    """The script must not carry figures of its own. They come in as arguments."""

    def test_source_has_no_years_and_no_currency_words(self):
        with io.open(SCRIPT, encoding="utf-8") as handle:
            source = handle.read()
        self.assertEqual(re.findall(r"\b(?:19|20)\d\d\b", source), [])
        for word in ("lakh", "crore", "rupee", "\u20b9"):
            self.assertNotIn(word, source.lower())

    def test_source_has_no_em_dash_and_is_ascii(self):
        with io.open(SCRIPT, encoding="utf-8") as handle:
            source = handle.read()
        self.assertEqual([char for char in source if ord(char) > 127], [])

    def test_period_arguments_have_no_defaults(self):
        parser = due.build_parser()
        defaults = vars(parser.parse_args(BASE))
        for name in ("form2_date", "amount", "pay_date", "intimation_by", "form3_date", "certificate_months",
                     "certificate_anchor", "today"):
            self.assertIsNone(defaults[name])


if __name__ == "__main__":
    unittest.main()
