"""Offline tests for skills/fast-ds-check/scripts/amounts.py.

Most examples use invented figures. The multi-unit regression passes the
published rate values from the rules sheet into the calculator.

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
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ folders out of the skill folder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "fast-ds-check", "scripts", "amounts.py")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


amounts = load(SCRIPT, "fds_amounts")


def run(*argv):
    """Call main() in-process. Returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = amounts.main([str(item) for item in argv])
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


def run_json(*argv):
    code, out, err = run(*(list(argv) + ["--json"]))
    if code != 0:
        raise AssertionError("exit %s: %s" % (code, err))
    return json.loads(out)


class RejectedMixin(object):

    def assert_rejected(self, args, needle=None):
        code, out, err = run(*args)
        self.assertEqual(code, 2, "expected exit code 2, got %r" % (code,))
        self.assertEqual(out, "")
        if needle:
            self.assertIn(needle, err)


CONVERT = ["convert", "--amount", "1234.5", "--from-currency", "AAA", "--to-currency", "BBB",
           "--rate", "80.25", "--rate-date", "2031-03-28", "--rate-source", "made-up rate, page 3"]


def swap(args, flag, value):
    args = list(args)
    args[args.index(flag) + 1] = value
    return args


def drop(args, flag):
    args = list(args)
    position = args.index(flag)
    del args[position:position + 2]
    return args


class NumberParsingTest(unittest.TestCase):

    def test_plain_numbers(self):
        self.assertEqual(amounts.parse_number("12", "x"), Decimal("12"))
        self.assertEqual(amounts.parse_number("12.50", "x"), Decimal("12.50"))
        self.assertEqual(amounts.parse_number(".5", "x"), Decimal("0.5"))
        self.assertEqual(amounts.parse_number(" 7 ", "x"), Decimal("7"))

    def test_commas_in_either_grouping_are_ignored(self):
        self.assertEqual(amounts.parse_number("1,234,567.89", "x"), Decimal("1234567.89"))
        self.assertEqual(amounts.parse_number("12,34,567.89", "x"), Decimal("1234567.89"))

    def test_anything_else_is_rejected(self):
        for bad in ("-1", "abc", "1e3", "", "1.2.3", "NaN", "Infinity", "12 apples", "+5"):
            with self.assertRaises(amounts.InputError):
                amounts.parse_number(bad, "x")

    def test_labelled_values(self):
        self.assertEqual(amounts.parse_labelled("shares=600", "--value", 1), ("shares", Decimal("600")))
        self.assertEqual(amounts.parse_labelled("a = b=6.5", "--value", 1), ("a = b", Decimal("6.5")))
        self.assertEqual(amounts.parse_labelled("42", "--value", 3), ("item 3", Decimal("42")))
        with self.assertRaises(amounts.InputError):
            amounts.parse_labelled("=5", "--value", 1)
        with self.assertRaises(amounts.InputError):
            amounts.parse_labelled("shares=lots", "--value", 1)


class DisplayTest(unittest.TestCase):

    def test_money_rounds_half_up(self):
        self.assertEqual(amounts.money(Decimal("2.344")), "2.34")
        self.assertEqual(amounts.money(Decimal("2.345")), "2.35")
        self.assertEqual(amounts.money(Decimal("0.005")), "0.01")
        self.assertEqual(amounts.money(Decimal("2.5"), 0), "3")
        self.assertEqual(amounts.money(Decimal("7")), "7.00")

    def test_trim_drops_trailing_zeros_and_exponents(self):
        self.assertEqual(amounts.trim(Decimal("80.2500")), "80.25")
        self.assertEqual(amounts.trim(Decimal("1E+3")), "1000")
        self.assertEqual(amounts.trim(Decimal("0.00")), "0")

    def test_indian_grouping(self):
        self.assertEqual(amounts.indian_grouping(Decimal("999")), "999.00")
        self.assertEqual(amounts.indian_grouping(Decimal("1000")), "1,000.00")
        self.assertEqual(amounts.indian_grouping(Decimal("123456")), "1,23,456.00")
        self.assertEqual(amounts.indian_grouping(Decimal("1234567.5")), "12,34,567.50")
        self.assertEqual(amounts.indian_grouping(Decimal("123456789"), 0), "12,34,56,789")


class ConvertTest(RejectedMixin, unittest.TestCase):

    def test_amount_times_rate(self):
        result = run_json(*CONVERT)
        self.assertEqual(result["formula"], "1234.5 x 80.25")
        self.assertEqual(result["unrounded"], "99068.625")
        self.assertEqual(result["result"], "99068.63")
        self.assertEqual(result["result_indian_grouping"], "99,068.63")
        self.assertEqual(result["rounding"], "half up to 2 decimal place(s)")

    def test_rate_date_and_source_are_echoed(self):
        result = run_json(*CONVERT)
        self.assertEqual(result["inputs"]["rate_date"], "2031-03-28")
        self.assertEqual(result["inputs"]["rate_source"], "made-up rate, page 3")
        self.assertEqual(result["inputs"]["rate_quote"], "80.25 BBB for 1 AAA")
        code, out, _ = run(*CONVERT)
        self.assertEqual(code, 0)
        for expected in ("2031-03-28", "made-up rate, page 3", "80.25 BBB for 1 AAA", "1234.5 x 80.25",
                         "99068.63 BBB", "Rounded half up to 2 decimal place(s)", "R9"):
            self.assertIn(expected, out)

    def test_rate_quoted_the_other_way_round_divides(self):
        args = swap(swap(CONVERT, "--amount", "5000"), "--rate", "3") + ["--rate-is-source-per-target"]
        result = run_json(*args)
        self.assertEqual(result["formula"], "5000 / 3")
        self.assertEqual(result["result"], "1666.67")
        self.assertEqual(result["inputs"]["rate_quote"], "3 AAA for 1 BBB")
        self.assertEqual(result["unrounded"], "1666.6666666667")

    def test_copying_the_rbi_rate_preserves_its_units_and_the_limit_result(self):
        rule = (Path(SCRIPT).parents[1] / "references" / "rules" / "R09.md").read_text(encoding="utf-8")
        for currency, field, units, expected in (
            ("JPY", "jpy_inr_for_100_yen_on_2026_03_30", "100", "592500.00"),
            ("IDR", "idr_inr_for_10000_rupiah_on_2026_03_30", "10000", "5570.77"),
        ):
            with self.subTest(currency=currency):
                value = re.search(r"^- Value: " + field + r" = (\S+)$", rule, re.MULTILINE)
                self.assertIsNotNone(value, field)
                result = run_json("convert", "--amount", "1000000", "--from-currency", currency,
                                  "--to-currency", "INR", "--rate", value.group(1),
                                  "--rate-date", "2026-03-30", "--rate-source", "R9.10 RBI archive")
                self.assertEqual(result["inputs"]["rate_per"], units)
                self.assertEqual(result["result"], expected)
                self.assertEqual(run_json("total", "--value", result["result"], "--limit", "50000000")["position"],
                                 "under")

    def test_quoted_unit_in_the_inverse_direction_and_no_premature_rounding(self):
        args = swap(swap(CONVERT, "--amount", "5570.77"), "--rate", "55.7077")
        inverse = run_json(*(args + ["--rate-per", "10,000", "--rate-is-source-per-target"]))
        self.assertEqual(inverse["result"], "1000000.00")
        self.assertEqual(inverse["inputs"]["rate_quote"], "55.7077 AAA for 10000 BBB")
        self.assertEqual(inverse["formula"], "5570.77 x 10000 / 55.7077")
        forward = run_json(*(args + ["--rate-per", "10000"]))
        self.assertEqual(forward["result"], "31.03")
        self.assertEqual(forward["inputs"]["rate_quote"], "55.7077 BBB for 10000 AAA")

    def test_invalid_or_repeated_quote_units_are_rejected(self):
        for units in ("0", "1.5", "-1", "", "invalid"):
            self.assert_rejected(CONVERT + ["--rate-per", units], "--rate-per")
        for rate in ("5/", "5/100/100"):
            self.assert_rejected(swap(CONVERT, "--rate", rate), "--rate-per")
        self.assert_rejected(swap(CONVERT, "--rate", "5/100") + ["--rate-per", "100"], "only once")

    def test_decimals_can_be_changed(self):
        self.assertEqual(run_json(*(CONVERT + ["--decimals", "0"]))["result"], "99069")
        self.assertEqual(run_json(*(CONVERT + ["--decimals", "3"]))["result"], "99068.625")
        self.assertEqual(run_json(*(CONVERT + ["--decimals", "0"]))["rounding"], "half up to 0 decimal place(s)")

    def test_two_steps_chain(self):
        first = run_json("convert", "--amount", "900", "--from-currency", "CCC", "--to-currency", "AAA",
                         "--rate", "4", "--rate-is-source-per-target", "--rate-date", "2031-03-28",
                         "--rate-source", "made-up")
        self.assertEqual(first["result"], "225.00")
        second = run_json("convert", "--amount", first["result"], "--from-currency", "AAA", "--to-currency", "BBB",
                          "--rate", "80.25", "--rate-date", "2031-03-28", "--rate-source", "made-up")
        self.assertEqual(second["result"], "18056.25")

    def test_bad_input(self):
        self.assert_rejected(swap(CONVERT, "--amount", "-10"), "plain number")
        self.assert_rejected(swap(CONVERT, "--rate", "0"), "cannot be zero")
        self.assert_rejected(swap(CONVERT, "--rate", "eighty"), "plain number")
        self.assert_rejected(swap(CONVERT, "--rate-date", "28/03/2031"), "YYYY-MM-DD")
        self.assert_rejected(swap(CONVERT, "--rate-source", "  "), "--rate-source")
        self.assert_rejected(CONVERT + ["--decimals", "12"], "--decimals")

    def test_rate_date_source_and_rate_are_required(self):
        for flag in ("--amount", "--from-currency", "--to-currency", "--rate", "--rate-date", "--rate-source"):
            self.assert_rejected(drop(CONVERT, flag), flag)


class TotalTest(RejectedMixin, unittest.TestCase):

    def test_under_the_limit(self):
        result = run_json("total", "--value", "shares=600", "--value", "bank account=350.5", "--limit", "1000")
        self.assertEqual(result["total"], "950.5")
        self.assertEqual(result["position"], "under")
        self.assertEqual(result["difference"], "49.5")
        self.assertIn("under the limit 1000.00 by 49.50", result["summary"])

    def test_equal_to_the_limit_is_reported_as_equal(self):
        result = run_json("total", "--value", "a=400", "--value", "b=600", "--limit", "1000")
        self.assertEqual(result["position"], "equal")
        self.assertEqual(result["difference"], "0")
        self.assertIn("exactly equal", result["summary"])
        self.assertIn("rules sheet", result["summary"])

    def test_over_the_limit(self):
        result = run_json("total", "--value", "a=400", "--value", "b=600.01", "--limit", "1000")
        self.assertEqual(result["position"], "over")
        self.assertEqual(result["difference"], "0.01")
        self.assertIn("over the limit 1000.00 by 0.01", result["summary"])

    def test_small_differences_are_exact(self):
        values = ["--value", "a=0.1", "--value", "b=0.2"]
        self.assertEqual(run_json(*(["total"] + values + ["--limit", "0.3"]))["position"], "equal")

    def test_labels_and_bare_amounts(self):
        result = run_json("total", "--value", "12", "--value", "second item=8", "--limit", "1000",
                          "--limit-label", "demo limit")
        labels = [item["label"] for item in result["inputs"]["values"]]
        self.assertEqual(labels, ["item 1", "second item"])
        self.assertEqual(result["inputs"]["limit_label"], "demo limit")

    def test_text_output_shows_each_value_and_the_sum(self):
        code, out, _ = run("total", "--value", "shares=600", "--value", "bank account=350.5", "--limit", "1000",
                           "--limit-label", "demo limit")
        self.assertEqual(code, 0)
        for expected in ("shares", "bank account", "600.00 + 350.50 = 950.50", "demo limit", "1,000.00",
                         "under the limit", "R6", "R7"):
            self.assertIn(expected, out)

    def test_exit_code_is_zero_whatever_the_position(self):
        self.assertEqual(run("total", "--value", "2000", "--limit", "1000")[0], 0)

    def test_bad_input(self):
        self.assert_rejected(["total", "--value", "a=-5", "--limit", "10"], "plain number")
        self.assert_rejected(["total", "--value", "a=5"], "--limit")
        self.assert_rejected(["total", "--limit", "10"], "--value")
        self.assert_rejected(["total", "--value", "a=5", "--limit", "ten"], "plain number")


PERCENT = ["payable", "--base", "asset one=6000", "--base", "income=2000", "--tax-percent", "7"]


class PayableTest(RejectedMixin, unittest.TestCase):

    def test_tax_plus_an_additional_amount_measured_on_the_tax(self):
        result = run_json(*(PERCENT + ["--additional-percent-of-tax", "50"]))
        self.assertEqual(result["tax_total"], "560")
        self.assertEqual(result["additional_amount"], "280")
        self.assertEqual(result["total"], "840")
        names = [item["name"] for item in result["components"]]
        self.assertEqual(names, ["tax on asset one", "tax on income", "additional amount"])
        self.assertEqual(result["inputs"]["additional_measured_on"], "tax")

    def test_additional_amount_measured_on_the_base_values(self):
        result = run_json(*(PERCENT + ["--additional-percent-of-base", "3"]))
        self.assertEqual(result["tax_total"], "560")
        self.assertEqual(result["additional_amount"], "240")
        self.assertEqual(result["total"], "800")
        self.assertEqual(result["inputs"]["additional_measured_on"], "base")

    def test_the_two_ways_of_stating_the_additional_amount_can_agree(self):
        on_tax = run_json("payable", "--base", "1000", "--tax-percent", "8", "--additional-percent-of-tax", "25")
        on_base = run_json("payable", "--base", "1000", "--tax-percent", "8", "--additional-percent-of-base", "2")
        self.assertEqual(on_tax["total"], on_base["total"])
        self.assertEqual(on_tax["total"], "100")

    def test_additional_amount_of_zero(self):
        result = run_json(*(PERCENT + ["--additional-percent-of-tax", "0"]))
        self.assertEqual(result["additional_amount"], "0")
        self.assertEqual(result["total"], "560")

    def test_flat_amount_only(self):
        result = run_json("payable", "--flat-amount", "300")
        self.assertEqual(result["total"], "300")
        self.assertEqual(result["components"], [{"name": "flat amount", "amount": "300"}])
        self.assertIsNone(result["inputs"]["tax_percent"])

    def test_percentage_part_and_flat_part_together(self):
        result = run_json(*(PERCENT + ["--additional-percent-of-tax", "50", "--flat-amount", "300"]))
        self.assertEqual(result["total"], "1140")
        self.assertEqual(result["flat_amount"], "300")
        self.assertEqual(len(result["components"]), 4)

    def test_fractions_stay_exact(self):
        result = run_json("payable", "--base", "333.33", "--tax-percent", "7.5", "--additional-percent-of-tax", "33")
        self.assertEqual(result["tax_total"], "24.99975")
        self.assertEqual(result["additional_amount"], "8.2499175")
        self.assertEqual(result["total"], "33.2496675")

    def test_text_output_shows_each_component_and_the_total(self):
        code, out, _ = run(*(PERCENT + ["--additional-percent-of-tax", "50", "--flat-amount", "300"]))
        self.assertEqual(code, 0)
        for expected in ("Tax on asset one = 6000.00 x 7 / 100 = 420.00",
                         "Tax on income = 2000.00 x 7 / 100 = 140.00",
                         "Total tax = 420.00 + 140.00 = 560.00",
                         "Additional amount = 560.00 x 50 / 100 = 280.00",
                         "Flat amount = 300.00",
                         "Total payable = 560.00 + 280.00 + 300.00 = 1140.00",
                         "Indian digit grouping: 1,140.00", "R5", "R6", "R7", "Form 2"):
            self.assertIn(expected, out)

    def test_parts_that_do_not_add_up_after_rounding_carry_a_note(self):
        uneven = run_json("payable", "--base", "x=41.15", "--tax-percent", "30",
                          "--additional-percent-of-tax", "100", "--flat-amount", "300")
        self.assertEqual(uneven["total"], "324.69")
        self.assertIn("Total payable = 12.35 + 12.35 + 300.00 = 324.69", uneven["working"])
        self.assertTrue(any("the total is rounded once, from the exact figures" in line for line in uneven["working"]))
        even = run_json("payable", "--base", "x=1000", "--tax-percent", "30",
                        "--additional-percent-of-tax", "100", "--flat-amount", "300")
        self.assertFalse(any("rounded once" in line for line in even["working"]))

    def test_nothing_has_a_default(self):
        self.assert_rejected(["payable"], "--base")
        self.assert_rejected(["payable", "--base", "x=5"], "--tax-percent")
        self.assert_rejected(["payable", "--base", "x=5", "--tax-percent", "7"], "additional percentage")
        self.assert_rejected(["payable", "--tax-percent", "7"], "without any --base")
        self.assert_rejected(["payable", "--flat-amount", "300", "--additional-percent-of-tax", "50"],
                             "without any --base")

    def test_only_one_way_of_stating_the_additional_amount(self):
        self.assert_rejected(PERCENT + ["--additional-percent-of-tax", "50", "--additional-percent-of-base", "3"],
                             "not both")

    def test_bad_numbers(self):
        self.assert_rejected(swap(PERCENT, "--tax-percent", "-7") + ["--additional-percent-of-tax", "50"])
        self.assert_rejected(PERCENT + ["--additional-percent-of-tax", "half"], "plain number")
        self.assert_rejected(["payable", "--flat-amount", "three hundred"], "plain number")
        self.assert_rejected(["payable", "--base", "x=-5", "--tax-percent", "7", "--additional-percent-of-tax", "1"])


TOLERANCE = ["tolerance", "--declared", "600", "--determined", "640", "--tolerance-percent", "9",
             "--measured-on", "declared"]


class ToleranceTest(RejectedMixin, unittest.TestCase):

    def test_inside(self):
        result = run_json(*TOLERANCE)
        self.assertEqual(result["difference"], "40")
        self.assertEqual(result["tolerance_amount"], "54")
        self.assertEqual(result["variance_percent"], "6.67")
        self.assertEqual(result["position"], "under")
        self.assertEqual(result["verdict"], "inside")
        self.assertEqual(result["direction"], "higher than the declared value")

    def test_outside(self):
        result = run_json(*swap(TOLERANCE, "--determined", "700"))
        self.assertEqual(result["position"], "over")
        self.assertEqual(result["verdict"], "outside")
        self.assertEqual(result["variance_percent"], "16.67")
        self.assertIn("over the tolerance amount 54.00 by 46.00", result["summary"])

    def test_exactly_at_the_tolerance_is_left_to_the_rule(self):
        result = run_json(*swap(TOLERANCE, "--determined", "654"))
        self.assertEqual(result["position"], "equal")
        self.assertEqual(result["verdict"], "at-the-edge")
        self.assertIn("R13", result["summary"])

    def test_a_lower_value_is_measured_the_same_way(self):
        result = run_json(*swap(TOLERANCE, "--determined", "560"))
        self.assertEqual(result["difference"], "40")
        self.assertEqual(result["direction"], "lower than the declared value")
        self.assertEqual(result["verdict"], "inside")

    def test_the_base_of_the_percentage_changes_the_answer(self):
        on_declared = run_json("tolerance", "--declared", "100", "--determined", "110", "--tolerance-percent",
                               "9.5", "--measured-on", "declared")
        on_determined = run_json("tolerance", "--declared", "100", "--determined", "110", "--tolerance-percent",
                                 "9.5", "--measured-on", "determined")
        self.assertEqual(on_declared["verdict"], "outside")      # 10 against 9.5
        self.assertEqual(on_determined["verdict"], "inside")     # 10 against 10.45
        self.assertEqual(on_determined["tolerance_amount"], "10.45")

    def test_equal_values(self):
        result = run_json(*swap(TOLERANCE, "--determined", "600"))
        self.assertEqual(result["difference"], "0")
        self.assertEqual(result["direction"], "the same as the declared value")
        self.assertEqual(result["verdict"], "inside")

    def test_text_output_shows_the_working(self):
        code, out, _ = run(*TOLERANCE)
        self.assertEqual(code, 0)
        for expected in ("Difference = 640.00 - 600.00 = 40.00", "6.67 percent of the declared value",
                         "Tolerance amount = 600.00 x 9 / 100 = 54.00", "Inside the tolerance", "R13"):
            self.assertIn(expected, out)

    def test_bad_input(self):
        self.assert_rejected(drop(TOLERANCE, "--measured-on"), "--measured-on")
        self.assert_rejected(drop(TOLERANCE, "--tolerance-percent"), "--tolerance-percent")
        self.assert_rejected(swap(TOLERANCE, "--measured-on", "average"), "invalid choice")
        self.assert_rejected(swap(TOLERANCE, "--declared", "0"), "zero")
        self.assert_rejected(swap(TOLERANCE, "--determined", "-1"))
        self.assert_rejected(swap(TOLERANCE, "--tolerance-percent", "nine"), "plain number")


class CommandLineTest(unittest.TestCase):

    def invoke(self, *argv):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, SCRIPT] + list(argv), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, env=env)

    def test_exit_codes(self):
        good = self.invoke(*(CONVERT + ["--json"]))
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertEqual(json.loads(good.stdout)["result"], "99068.63")
        bad = self.invoke("convert", "--amount", "5")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("required", bad.stderr)
        self.assertEqual(self.invoke().returncode, 2)

    def test_help_names_the_rule_ids_that_supply_each_figure(self):
        expected = {
            "convert": ("R9", "R18"),
            "total": ("R6", "R7", "R8", "R18"),
            "payable": ("R5", "R6", "R7"),
            "tolerance": ("R13",),
        }
        for command, rule_ids in expected.items():
            shown = self.invoke(command, "--help")
            self.assertEqual(shown.returncode, 0)
            for rule_id in rule_ids:
                self.assertRegex(shown.stdout, r"\b%s\b" % rule_id, "%s --help does not name %s" % (command, rule_id))


class NoFiguresTest(unittest.TestCase):
    """The script must not carry figures of its own. They come in as arguments."""

    def test_source_has_no_years_and_no_currency_words(self):
        with io.open(SCRIPT, encoding="utf-8") as handle:
            source = handle.read()
        self.assertEqual(re.findall(r"\b(?:19|20)\d\d\b", source), [])
        for word in ("lakh", "crore", "rupee", "\u20b9"):
            self.assertNotIn(word, source.lower())

    def test_source_is_ascii(self):
        with io.open(SCRIPT, encoding="utf-8") as handle:
            source = handle.read()
        self.assertEqual([char for char in source if ord(char) > 127], [])

    def test_rates_percentages_limits_and_amounts_have_no_defaults(self):
        parser = amounts.build_parser()
        payable = vars(parser.parse_args(["payable"]))
        for name in ("base", "tax_percent", "additional_percent_of_tax", "additional_percent_of_base", "flat_amount"):
            self.assertIsNone(payable[name])
        for command, flag in (("convert", "--rate"), ("total", "--limit"), ("tolerance", "--tolerance-percent")):
            code, _out, err = run(command)
            self.assertEqual(code, 2)
            self.assertIn(flag, err)


if __name__ == "__main__":
    unittest.main()
