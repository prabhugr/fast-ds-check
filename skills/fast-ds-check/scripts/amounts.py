#!/usr/bin/env python3
"""Do the arithmetic for the FAST-DS check and show the working.

Four jobs:
  convert    turn an amount in one currency into another at a given rate;
  total      add up values and compare the sum with a limit;
  payable    work out an amount payable from base values, a tax percentage,
             an additional amount, a flat amount, or a mix of these;
  tolerance  compare a declared value with another value against a tolerance.

This script holds no scheme figures. Every rate, percentage, fee, limit and
tolerance is an argument. Copy each one from the rules sheet, meaning
the rules snapshot under references/ as checked by scripts/verify_rules.py. The
rows to use are R9 for conversion, R6 and R7 for limits and amounts, R18 for
the small-value threshold and its conversion rate, and R13 for the tolerance.

Usage:
  python3 amounts.py convert --amount A --from-currency CODE --to-currency CODE
      --rate R [--rate-per N] --rate-date YYYY-MM-DD --rate-source "where the rate was read"
  python3 amounts.py total --value LABEL=A [--value LABEL=A ...] --limit L
  python3 amounts.py payable --base LABEL=A [--base LABEL=A ...] --tax-percent P
      --additional-percent-of-tax Q [--flat-amount F]
  python3 amounts.py payable --flat-amount F
  python3 amounts.py tolerance --declared A --determined B
      --tolerance-percent T --measured-on WHICH
  Add --json for machine-readable output. Run any of them with --help for
  every argument.

Amounts are plain numbers, zero or more. Commas are accepted and ignored.
Money is handled as exact decimals. Figures in the text output are shown to
two decimal places, rounded half up, and the script says so wherever it rounds.

Only the Python standard library is needed. The script reads no files, writes
no files and makes no network calls.
"""

import argparse
import json
import re
import sys
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

HUNDRED = Decimal(100)
BASE_DECLARED = "declared"
BASE_DETERMINED = "determined"
BASE_CHOICES = (BASE_DECLARED, BASE_DETERMINED)

RULES_SHEET_NOTE = "The rules sheet is the rules snapshot under references/ as checked by scripts/verify_rules.py for this run."


class InputError(ValueError):
    """An argument that cannot be used. Reported with exit code 2."""


# ----------------------------------------------------------------------------
# Parsing
# ----------------------------------------------------------------------------

def parse_number(text, name):
    cleaned = str(text).strip()
    if "," in cleaned and not re.match(r"^\d{1,3}((,\d\d)*|(,\d{3})*),\d{3}(\.\d*)?$", cleaned):
        raise InputError("%s has a comma that is not a thousands separator, got %r" % (name, text))
    cleaned = cleaned.replace(",", "").replace("_", "")
    if not re.match(r"^(\d+(\.\d*)?|\.\d+)$", cleaned):
        raise InputError("%s must be a plain number, zero or more, got %r" % (name, text))
    return Decimal(cleaned)


def parse_labelled(text, name, position):
    """Read LABEL=AMOUNT. A bare amount gets the label 'item N'."""
    raw = str(text)
    if "=" in raw:
        label, _, amount = raw.rpartition("=")
        label = label.strip()
        if not label:
            raise InputError("%s needs a label before the equals sign, got %r" % (name, text))
    else:
        label, amount = "item %d" % position, raw
    return label, parse_number(amount, "%s %s" % (name, label))


def parse_date(text, name):
    try:
        return datetime.strptime(str(text).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise InputError("%s must be a real date written as YYYY-MM-DD, got %r" % (name, text))


def parse_places(text, name):
    cleaned = str(text).strip()
    if not re.match(r"^\d$", cleaned):
        raise InputError("%s must be a whole number from 0 to 9, got %r" % (name, text))
    return int(cleaned)


# ----------------------------------------------------------------------------
# Display
# ----------------------------------------------------------------------------

def rounded(value, places=2):
    """Round half up to the given number of decimal places."""
    return value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def money(value, places=2):
    return format(rounded(value, places), "f")


def trim(value):
    """A Decimal as plain digits, without an exponent or trailing zeros."""
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def indian_grouping(value, places=2):
    """The same figure with Indian digit grouping: the last three digits, then pairs."""
    whole, _, fraction = money(value, places).partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        pairs = []
        while len(head) > 2:
            pairs.insert(0, head[-2:])
            head = head[:-2]
        if head:
            pairs.insert(0, head)
        whole = ",".join(pairs + [tail])
    return whole + ("." + fraction if fraction else "")


def with_grouping(value, places=2):
    plain = money(value, places)
    grouped = indian_grouping(value, places)
    if grouped == plain:
        return plain
    return "%s  (Indian digit grouping: %s)" % (plain, grouped)


def emit(text):
    """Print, falling back to plain ASCII on consoles that cannot show a character."""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("ascii", "replace").decode("ascii"))


def position_of(value, mark):
    if value < mark:
        return "under"
    if value == mark:
        return "equal"
    return "over"


# ----------------------------------------------------------------------------
# convert
# ----------------------------------------------------------------------------

def run_convert(args):
    amount = parse_number(args.amount, "--amount")
    rate_text, slash, denominator = args.rate.partition("/")
    if slash and args.rate_per is not None:
        raise InputError("give the quote units in --rate R/N or --rate-per N only once")
    rate = parse_number(rate_text, "--rate")
    units_text = denominator if slash else args.rate_per
    units = parse_number("1" if units_text is None else units_text, "--rate-per")
    if units == 0 or units != units.to_integral_value():
        raise InputError("--rate-per must be a positive whole number of quoted currency units")
    rate_date = parse_date(args.rate_date, "--rate-date")
    places = parse_places(args.decimals, "--decimals")
    source = args.from_currency.strip()
    target = args.to_currency.strip()
    rate_source = args.rate_source.strip()
    if not source or not target:
        raise InputError("--from-currency and --to-currency cannot be empty")
    if not rate_source:
        raise InputError("--rate-source cannot be empty; say where the rate was read")
    if rate == 0:
        raise InputError("--rate cannot be zero")
    if args.rate_is_source_per_target:
        price_currency, unit_currency = source, target
        factor, divisor = units, rate
    else:
        price_currency, unit_currency = target, source
        factor, divisor = rate, units
    quote = "%s %s for %s %s" % (trim(rate), price_currency, trim(units), unit_currency)
    unrounded = amount * factor / divisor
    formula = trim(amount)
    if not args.rate_is_source_per_target or units != 1:
        formula += " x " + trim(factor)
    if args.rate_is_source_per_target or units != 1:
        formula += " / " + trim(divisor)
    if divisor == 1:
        unrounded_text, unrounded_note = trim(unrounded), "exact product"
    else:
        unrounded_text = trim(rounded(unrounded, 10))
        unrounded_note = "shown to 10 decimal places"
    return {
        "tool": "fast-ds-check amounts.py convert",
        "inputs": {
            "amount": trim(amount),
            "from_currency": source,
            "to_currency": target,
            "rate": trim(rate),
            "rate_per": trim(units),
            "rate_quote": quote,
            "rate_date": rate_date.isoformat(),
            "rate_source": rate_source,
        },
        "formula": formula,
        "unrounded": unrounded_text,
        "unrounded_note": unrounded_note,
        "result": money(unrounded, places),
        "result_indian_grouping": indian_grouping(unrounded, places),
        "rounding": "half up to %d decimal place(s)" % places,
        "notes": [
            "The rate, its date and its source are echoed from the arguments. The rules sheet says which rate "
            "applies and for which day: R9 for values under the scheme, R18 for the small-value test.",
            "Rounding here is half up to %d decimal place(s). Use the rounding the form or the rules sheet calls "
            "for, and change it with --decimals." % places,
        ],
    }


def text_convert(result):
    inputs = result["inputs"]
    lines = ["Conversion (working)", ""]
    lines.append("Inputs")
    lines.append("  Amount        %s %s" % (inputs["amount"], inputs["from_currency"]))
    lines.append("  Rate          %s" % inputs["rate_quote"])
    lines.append("  Rate date     %s" % inputs["rate_date"])
    lines.append("  Rate source   %s" % inputs["rate_source"])
    lines.append("")
    lines.append("Working")
    lines.append("  %s = %s %s  (%s)" % (result["formula"], result["unrounded"], inputs["to_currency"],
                                         result["unrounded_note"]))
    lines.append("")
    lines.append("Result")
    grouped = result["result_indian_grouping"]
    extra = "" if grouped == result["result"] else "  (Indian digit grouping: %s)" % grouped
    lines.append("  %s %s%s" % (result["result"], inputs["to_currency"], extra))
    lines.append("  Rounded %s." % result["rounding"])
    lines.append("")
    lines.append("Note")
    lines.extend("  %s" % note for note in result["notes"])
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# total
# ----------------------------------------------------------------------------

def run_total(args):
    values = [parse_labelled(item, "--value", index) for index, item in enumerate(args.value, 1)]
    limit = parse_number(args.limit, "--limit")
    total = sum((amount for _label, amount in values), Decimal(0))
    position = position_of(total, limit)
    difference = abs(limit - total)
    if position == "under":
        summary = "The total %s is under the limit %s by %s." % (money(total), money(limit), money(difference))
    elif position == "over":
        summary = "The total %s is over the limit %s by %s." % (money(total), money(limit), money(difference))
    else:
        summary = ("The total %s is exactly equal to the limit. The words quoted in the rules sheet decide "
                   "whether a total equal to the limit is within it." % money(total))
    return {
        "tool": "fast-ds-check amounts.py total",
        "inputs": {
            "values": [{"label": label, "amount": trim(amount)} for label, amount in values],
            "limit": trim(limit),
            "limit_label": args.limit_label,
        },
        "total": trim(total),
        "total_indian_grouping": indian_grouping(total),
        "position": position,
        "difference": trim(difference),
        "summary": summary,
        "notes": [
            "The limit and the values are echoed from the arguments. The rules sheet gives each limit and says "
            "which values count towards it: R6 and R7 for the scheme limits, R18 for the small-value threshold. "
            "Run this once for each limit.",
        ],
    }


def text_total(result):
    inputs = result["inputs"]
    values = inputs["values"]
    width = max(len(item["label"]) for item in values)
    lines = ["Total against a limit (working)", ""]
    lines.append("Inputs")
    for item in values:
        lines.append("  %-*s  %s" % (width, item["label"], money(Decimal(item["amount"]))))
    label = " (%s)" % inputs["limit_label"] if inputs["limit_label"] else ""
    lines.append("  Limit%s: %s" % (label, with_grouping(Decimal(inputs["limit"]))))
    lines.append("")
    lines.append("Working")
    if len(values) > 1:
        lines.append("  %s = %s" % (" + ".join(money(Decimal(item["amount"])) for item in values),
                                    with_grouping(Decimal(result["total"]))))
    else:
        lines.append("  Total = %s" % with_grouping(Decimal(result["total"])))
    lines.append("")
    lines.append("Result")
    lines.append("  %s" % result["summary"])
    lines.append("")
    lines.append("Note")
    lines.extend("  %s" % note for note in result["notes"])
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# payable
# ----------------------------------------------------------------------------

def run_payable(args):
    bases = [parse_labelled(item, "--base", index) for index, item in enumerate(args.base or [], 1)]
    flat = parse_number(args.flat_amount, "--flat-amount") if args.flat_amount is not None else None
    of_tax = args.additional_percent_of_tax
    of_base = args.additional_percent_of_base
    if not bases and (args.tax_percent is not None or of_tax is not None or of_base is not None):
        raise InputError("a percentage was given without any --base value to apply it to")
    if not bases and flat is None:
        raise InputError("give at least one --base with its percentages, or a --flat-amount, or both")
    if of_tax is not None and of_base is not None:
        raise InputError("give --additional-percent-of-tax or --additional-percent-of-base, not both; "
                         "use the one that matches the words quoted in the rules sheet")

    components = []
    working = []
    tax_total = Decimal(0)
    additional = Decimal(0)
    inputs = {
        "bases": [{"label": label, "amount": trim(amount)} for label, amount in bases],
        "tax_percent": None,
        "additional_percent": None,
        "additional_measured_on": None,
        "flat_amount": trim(flat) if flat is not None else None,
    }
    if bases:
        if args.tax_percent is None:
            raise InputError("--tax-percent is needed when a --base is given")
        if of_tax is None and of_base is None:
            raise InputError("an additional percentage is needed when a --base is given: "
                             "--additional-percent-of-tax or --additional-percent-of-base (use 0 if there is none)")
        tax_percent = parse_number(args.tax_percent, "--tax-percent")
        inputs["tax_percent"] = trim(tax_percent)
        base_total = Decimal(0)
        for label, amount in bases:
            tax = amount * tax_percent / HUNDRED
            tax_total += tax
            base_total += amount
            components.append({"name": "tax on %s" % label, "amount": trim(tax)})
            working.append("Tax on %s = %s x %s / 100 = %s" % (label, money(amount), trim(tax_percent), money(tax)))
        if len(bases) > 1:
            working.append("Total tax = %s = %s" % (" + ".join(money(Decimal(c["amount"])) for c in components),
                                                   money(tax_total)))
            if sum(Decimal(money(Decimal(c["amount"]))) for c in components) != Decimal(money(tax_total)):
                working.append("  (each part is shown to 2 decimal places; the total is rounded once, from the exact figures)")
        if of_tax is not None:
            percent = parse_number(of_tax, "--additional-percent-of-tax")
            additional = tax_total * percent / HUNDRED
            inputs.update({"additional_percent": trim(percent), "additional_measured_on": "tax"})
            working.append("Additional amount = %s x %s / 100 = %s  (percentage of the tax)"
                           % (money(tax_total), trim(percent), money(additional)))
        else:
            percent = parse_number(of_base, "--additional-percent-of-base")
            additional = base_total * percent / HUNDRED
            inputs.update({"additional_percent": trim(percent), "additional_measured_on": "base"})
            working.append("Additional amount = %s x %s / 100 = %s  (percentage of the base values)"
                           % (money(base_total), trim(percent), money(additional)))
        components.append({"name": "additional amount", "amount": trim(additional)})
    if flat is not None:
        components.append({"name": "flat amount", "amount": trim(flat)})
        working.append("Flat amount = %s" % money(flat))
    total = tax_total + additional + (flat if flat is not None else Decimal(0))
    parts = []
    if bases:
        parts.extend([money(tax_total), money(additional)])
    if flat is not None:
        parts.append(money(flat))
    if len(parts) > 1:
        working.append("Total payable = %s = %s" % (" + ".join(parts), money(total)))
        if sum(Decimal(part) for part in parts) != Decimal(money(total)):
            working.append("  (each part is shown to 2 decimal places; the total is rounded once, from the exact figures)")
    else:
        working.append("Total payable = %s" % money(total))
    return {
        "tool": "fast-ds-check amounts.py payable",
        "inputs": inputs,
        "components": components,
        "tax_total": trim(tax_total),
        "additional_amount": trim(additional),
        "flat_amount": trim(flat) if flat is not None else None,
        "total": trim(total),
        "total_indian_grouping": indian_grouping(total),
        "working": working,
        "notes": [
            "Every percentage and amount is echoed from the arguments. R6 and R7 in the rules sheet give them, "
            "and R5 says which category each asset or income item falls under.",
            "Figures are shown to 2 decimal places, rounded half up. No other rounding is applied. The order in "
            "Form 2 states the amount to pay, and it prevails over this working.",
        ],
    }


def text_payable(result):
    inputs = result["inputs"]
    lines = ["Amount payable (working)", ""]
    lines.append("Inputs")
    for item in inputs["bases"]:
        lines.append("  Base value, %s: %s" % (item["label"], money(Decimal(item["amount"]))))
    if inputs["tax_percent"] is not None:
        lines.append("  Tax: %s percent of each base value" % inputs["tax_percent"])
        measured = "the tax" if inputs["additional_measured_on"] == "tax" else "the base values"
        lines.append("  Additional amount: %s percent of %s" % (inputs["additional_percent"], measured))
    if inputs["flat_amount"] is not None:
        lines.append("  Flat amount: %s" % money(Decimal(inputs["flat_amount"])))
    lines.append("")
    lines.append("Working")
    lines.extend("  %s" % line for line in result["working"])
    lines.append("")
    lines.append("Result")
    lines.append("  Total payable: %s" % with_grouping(Decimal(result["total"])))
    lines.append("")
    lines.append("Note")
    lines.extend("  %s" % note for note in result["notes"])
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# tolerance
# ----------------------------------------------------------------------------

def run_tolerance(args):
    declared = parse_number(args.declared, "--declared")
    determined = parse_number(args.determined, "--determined")
    percent = parse_number(args.tolerance_percent, "--tolerance-percent")
    base_name = args.measured_on
    base_value = declared if base_name == BASE_DECLARED else determined
    if base_value == 0:
        raise InputError("the %s value is zero, so a percentage of it cannot be worked out" % base_name)
    difference = abs(determined - declared)
    if determined > declared:
        direction = "higher than the declared value"
    elif determined < declared:
        direction = "lower than the declared value"
    else:
        direction = "the same as the declared value"
    allowed = base_value * percent / HUNDRED
    variance_percent = difference * HUNDRED / base_value
    position = position_of(difference, allowed)
    gap = abs(difference - allowed)
    if position == "under":
        verdict = "inside"
        summary = ("The difference %s is under the tolerance amount %s by %s. Inside the tolerance."
                   % (money(difference), money(allowed), money(gap)))
    elif position == "over":
        verdict = "outside"
        summary = ("The difference %s is over the tolerance amount %s by %s. Outside the tolerance."
                   % (money(difference), money(allowed), money(gap)))
    else:
        verdict = "at-the-edge"
        summary = ("The difference %s is exactly equal to the tolerance amount. The words quoted for R13 in the "
                   "rules sheet decide which side that falls on." % money(difference))
    return {
        "tool": "fast-ds-check amounts.py tolerance",
        "inputs": {
            "declared": trim(declared),
            "determined": trim(determined),
            "tolerance_percent": trim(percent),
            "measured_on": base_name,
        },
        "difference": trim(difference),
        "direction": direction,
        "variance_percent": money(variance_percent),
        "tolerance_amount": trim(allowed),
        "position": position,
        "verdict": verdict,
        "summary": summary,
        "working": [
            "Difference = %s - %s = %s" % (money(max(declared, determined)), money(min(declared, determined)),
                                           money(difference)),
            "As a percentage = %s / %s x 100 = %s percent of the %s value"
            % (money(difference), money(base_value), money(variance_percent), base_name),
            "Tolerance amount = %s x %s / 100 = %s" % (money(base_value), trim(percent), money(allowed)),
            "So the difference is %s percent of the %s value, against a tolerance of %s percent"
            % (money(variance_percent), base_name, trim(percent)),
        ],
        "notes": [
            "The tolerance and the value it is measured on are echoed from the arguments. R13 in the rules sheet "
            "gives both, and says which assets the tolerance covers and which direction of difference it speaks of.",
            "The comparison uses exact figures. The percentage is shown to 2 decimal places, rounded half up.",
        ],
    }


def text_tolerance(result):
    inputs = result["inputs"]
    lines = ["Tolerance check (working)", ""]
    lines.append("Inputs")
    lines.append("  Declared value     %s" % money(Decimal(inputs["declared"])))
    lines.append("  Value to compare   %s  (%s)" % (money(Decimal(inputs["determined"])), result["direction"]))
    lines.append("  Tolerance          %s percent of the %s value"
                 % (inputs["tolerance_percent"], inputs["measured_on"]))
    lines.append("")
    lines.append("Working")
    lines.extend("  %s" % line for line in result["working"])
    lines.append("")
    lines.append("Result")
    lines.append("  %s" % result["summary"])
    lines.append("")
    lines.append("Note")
    lines.extend("  %s" % note for note in result["notes"])
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# Command line
# ----------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="amounts.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(dest="command", metavar="{convert,total,payable,tolerance}")
    commands.required = True

    convert = commands.add_parser(
        "convert", help="Convert an amount at a given rate and show the working.",
        description="Convert an amount at a given rate. The rate, its date and its source come from the rules "
                    "sheet: R9 for values under the scheme, R18 for the small-value test. For a conversion in "
                    "two steps, run this twice.",
        epilog=RULES_SHEET_NOTE)
    needed = convert.add_argument_group("required arguments")
    needed.add_argument("--amount", required=True, metavar="A", help="Amount in the source currency.")
    needed.add_argument("--from-currency", required=True, metavar="CODE", help="Source currency, for example its code.")
    needed.add_argument("--to-currency", required=True, metavar="CODE", help="Target currency.")
    needed.add_argument("--rate", required=True, metavar="R",
                        help="R9 or R18 quoted rate. Copy R/N when the sheet gives the price R for N units "
                             "of the source currency. A plain R means per one unless --rate-per is given.")
    needed.add_argument("--rate-date", required=True, metavar="YYYY-MM-DD",
                        help="R9 or R18: the day the rate was published for, as the source states it.")
    needed.add_argument("--rate-source", required=True, metavar="TEXT",
                        help="R9 or R18: where the rate was read: source id, locator, and the publisher of the "
                             "rate.")
    convert.add_argument("--rate-per", metavar="N",
                         help="Number of currency units in the published quote denominator. Use with a plain "
                              "--rate. With --rate-is-source-per-target, N counts units of the target currency.")
    convert.add_argument("--rate-is-source-per-target", action="store_true",
                         help="Use when the published rate gives a price in the source currency for the "
                              "stated number of units of the target currency.")
    convert.add_argument("--decimals", default="2", metavar="N",
                         help="Decimal places for the result, rounded half up. Default 2.")
    convert.add_argument("--json", action="store_true", help="Print JSON instead of text.")

    total = commands.add_parser(
        "total", help="Add up values and compare the sum with a limit.",
        description="Add up values and compare the sum with a limit. The limit comes from the rules sheet: R6 "
                    "or R7 for a scheme limit, R18 for the small-value threshold. The same rows say which values "
                    "count towards it. Run once for each limit, and once for each reading of the values when "
                    "the words leave more than one open.",
        epilog=RULES_SHEET_NOTE)
    needed = total.add_argument_group("required arguments")
    needed.add_argument("--value", required=True, action="append", metavar="LABEL=A",
                        help="One value to include, worked out under R8 and R9, in the currency of the limit. "
                             "Repeat for each item.")
    needed.add_argument("--limit", required=True, metavar="L",
                        help="R6 or R7 for a scheme limit, R18 for the small-value threshold: the figure quoted "
                             "in the rules sheet for this group of items.")
    total.add_argument("--limit-label", metavar="TEXT", help="A short name for the limit, shown in the output.")
    total.add_argument("--json", action="store_true", help="Print JSON instead of text.")

    payable = commands.add_parser(
        "payable", help="Work out an amount payable and show each component.",
        description="Work out an amount payable. Give base values with a tax percentage and an additional "
                    "percentage, or a flat amount, or both when one declaration has items of both kinds. "
                    "The percentages come from R6 and the flat amount from R7 in the rules sheet. "
                    "Nothing has a default: a percentage part needs --base, --tax-percent and one of the two "
                    "additional percentages.",
        epilog=RULES_SHEET_NOTE)
    part = payable.add_argument_group("percentage part (give these together)")
    part.add_argument("--base", action="append", metavar="LABEL=A",
                      help="A base value the tax percentage applies to (R5 for which items, R8 and R9 for their "
                           "values). Repeat for each item.")
    part.add_argument("--tax-percent", metavar="P",
                      help="R6: the tax rate in percent, applied to each base value.")
    part.add_argument("--additional-percent-of-tax", metavar="Q",
                      help="R6: the additional amount, as a percentage of the tax. Use this when the words "
                           "quoted in the rules sheet measure it on the tax.")
    part.add_argument("--additional-percent-of-base", metavar="Q",
                      help="R6: the additional amount, as a percentage of the base values. Use this when the "
                           "words quoted in the rules sheet measure it on the value. Give one of the two "
                           "additional percentages, and 0 if the rules sheet gives none.")
    flat = payable.add_argument_group("flat part")
    flat.add_argument("--flat-amount", metavar="F",
                      help="R7: a flat amount, as quoted in the rules sheet. R7 also says how many times it is paid.")
    payable.add_argument("--json", action="store_true", help="Print JSON instead of text.")

    tolerance = commands.add_parser(
        "tolerance", help="Compare a declared value with another value against a tolerance.",
        description="Compare a declared value with another value against a tolerance. The tolerance and the "
                    "value it is measured on come from R13 in the rules sheet.",
        epilog=RULES_SHEET_NOTE)
    needed = tolerance.add_argument_group("required arguments")
    needed.add_argument("--declared", required=True, metavar="A", help="The value declared, or planned to be declared.")
    needed.add_argument("--determined", required=True, metavar="B",
                        help="The value to compare it with, for example a second valuation.")
    needed.add_argument("--tolerance-percent", required=True, metavar="T",
                        help="R13: the tolerance in percent, as quoted in the rules sheet.")
    needed.add_argument("--measured-on", required=True, choices=BASE_CHOICES, metavar="WHICH",
                        help="R13: the value the percentage is measured on, as the quoted words state it. "
                             "One of: %s." % ", ".join(BASE_CHOICES))
    tolerance.add_argument("--json", action="store_true", help="Print JSON instead of text.")
    return parser


RUNNERS = {
    "convert": (run_convert, text_convert),
    "total": (run_total, text_total),
    "payable": (run_payable, text_payable),
    "tolerance": (run_tolerance, text_tolerance),
}


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    run, render = RUNNERS[args.command]
    try:
        result = run(args)
    except InputError as error:
        parser.error(str(error))  # exits with code 2
    emit(json.dumps(result, indent=2) if args.json else render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
