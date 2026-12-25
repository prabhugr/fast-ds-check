#!/usr/bin/env python3
"""Work out dates for the FAST-DS check.

Three jobs:
  today     today's date in India, taken from the system clock;
  window    whether the scheme window is open on a given day, and the days left;
  schedule  the dates that follow Form 1: the order in Form 2, the payment
            period, the further period with interest, and the certificate.

This script holds no scheme figures. Every period, every starting point and
every rate is an argument. Copy each one from the rules sheet, meaning
the rules snapshot under references/ as checked by scripts/verify_rules.py. The
rows to use are R1 for the window and R14 for everything after Form 1.

Usage:
  python3 due_dates.py today
  python3 due_dates.py window --closing-date YYYY-MM-DD [--opening-date YYYY-MM-DD]
  python3 due_dates.py schedule --form1-date YYYY-MM-DD
      --order-months N --order-anchor ANCHOR
      --pay-months N --pay-anchor ANCHOR
      --further-months N --interest-percent-per-month P --part-month HOW
      [--form2-date YYYY-MM-DD] [--amount A] [--pay-date YYYY-MM-DD]
      [--instalment YYYY-MM-DD=PRINCIPAL ...]
  Add --json for machine-readable output. Add --today YYYY-MM-DD to fix the day.
  Run any of them with --help for every argument.

ANCHOR says where a period starts. Pick the one that matches the words quoted
in the rules sheet:
  event-date     "within N months from the date of X". The period ends on the
                 same day of the month N months later, or on the last day of
                 that month when it has no such day.
  end-of-month   "within N months from the end of the month in which X
                 happened". The period ends on the last day of the Nth month
                 after the month of X.

HOW says how a part of a month of delay is counted for interest:
  counts-as-full a part of a month is charged as a whole month;
  ignored        only completed months are charged.

Only the Python standard library is needed. The script reads no files, writes
no files and makes no network calls.
"""

import argparse
import calendar
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

EVENT_DATE = "event-date"
END_OF_MONTH = "end-of-month"
ANCHORS = (EVENT_DATE, END_OF_MONTH)

PART_FULL = "counts-as-full"
PART_IGNORED = "ignored"
PART_CHOICES = (PART_FULL, PART_IGNORED)

INTIMATION_OUTER = "outer-limit"
INTIMATION_NORMAL = "normal-last-date"
INTIMATION_CHOICES = (INTIMATION_OUTER, INTIMATION_NORMAL)

# India Standard Time is UTC plus five and a half hours all year round.
INDIA_OFFSET = timedelta(hours=5, minutes=30)

RULES_SHEET_NOTE = "The rules sheet is the rules snapshot under references/ as checked by scripts/verify_rules.py for this run."

CLOSING_NOTE = (
    "These are calendar computations from the figures passed in.",
    "A date shown on the order or on the portal prevails over a date computed here.",
    "Banks and portals can be slow on a last day.",
)


class InputError(ValueError):
    """An argument that cannot be used. Reported with exit code 2."""


# ----------------------------------------------------------------------------
# Parsing
# ----------------------------------------------------------------------------

def parse_date(text, name):
    try:
        return datetime.strptime(str(text).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise InputError("%s must be a real date written as YYYY-MM-DD, got %r" % (name, text))


def parse_months(text, name):
    cleaned = str(text).strip()
    if not re.match(r"^\d+$", cleaned):
        raise InputError("%s must be a whole number of months, zero or more, got %r" % (name, text))
    return int(cleaned)


def parse_number(text, name):
    cleaned = str(text).strip()
    if "," in cleaned and not re.match(r"^\d{1,3}((,\d\d)*|(,\d{3})*),\d{3}(\.\d*)?$", cleaned):
        raise InputError("%s has a comma that is not a thousands separator, got %r" % (name, text))
    cleaned = cleaned.replace(",", "").replace("_", "")
    if not re.match(r"^(\d+(\.\d*)?|\.\d+)$", cleaned):
        raise InputError("%s must be a plain number, zero or more, got %r" % (name, text))
    return Decimal(cleaned)


def parse_instalment(text):
    day, separator, principal = text.partition("=")
    if not separator:
        raise InputError("--instalment needs YYYY-MM-DD=PRINCIPAL")
    paid = parse_date(day, "--instalment date")
    amount = parse_number(principal, "--instalment principal")
    if amount == 0:
        raise InputError("--instalment principal must be positive")
    return paid, amount


# ----------------------------------------------------------------------------
# Calendar arithmetic
# ----------------------------------------------------------------------------

def shift_month(year, month, count):
    """Return (year, month) for the month that is count months after the given one."""
    index = year * 12 + (month - 1) + count
    return index // 12, index % 12 + 1


def end_of_month(day):
    return date(day.year, day.month, calendar.monthrange(day.year, day.month)[1])


def add_months_same_day(day, count):
    """Same day of the month, count months on. Falls back to the last day of a shorter month."""
    year, month = shift_month(day.year, day.month, count)
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def add_months_month_end(day, count):
    """Last day of the month that is count months after the month of day."""
    year, month = shift_month(day.year, day.month, count)
    return date(year, month, calendar.monthrange(year, month)[1])


def step(day, count, anchor):
    """Move count months on from day under the given anchor."""
    if anchor == END_OF_MONTH:
        return add_months_month_end(day, count)
    return add_months_same_day(day, count)


def period_end(event, months, anchor, what):
    """Last day of a period of months that starts from event. Returns (date, working)."""
    last = step(event, months, anchor)
    if anchor == END_OF_MONTH:
        working = ("end of the month of %s (%s) is %s; %d month(s) on, month end to month end, is %s"
                   % (what, iso(event), iso(end_of_month(event)), months, iso(last)))
    else:
        working = ("%s (%s) plus %d month(s), same day of the month, is %s"
                   % (what, iso(event), months, iso(last)))
    return last, working


def count_delay(last, paid, anchor, part_month, limit):
    """Months of delay to charge for a payment made after last.

    Month j of the delay ends on the day reached by moving j months on from
    last. Returns (months charged, completed months, True when a part month
    is left over). limit caps the search.
    """
    if paid <= last:
        return 0, 0, False
    number = 1
    while step(last, number, anchor) < paid and number <= limit:
        number += 1
    exact = step(last, number, anchor) == paid
    completed = number if exact else number - 1
    has_part = not exact
    charged = number if (exact or part_month == PART_FULL) else number - 1
    return charged, completed, has_part


def india_today(now_utc=None):
    """Return (date in India, the UTC moment it was derived from)."""
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)
    return (now_utc + INDIA_OFFSET).date(), now_utc


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------

def iso(day):
    return day.isoformat()


def money(value):
    return format(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")


def trim(value):
    """A Decimal as plain digits, without an exponent or trailing zeros."""
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def days_between(today, day):
    return (day - today).days


def days_phrase(count):
    if count > 0:
        return "%d day(s) left" % count
    if count == 0:
        return "today is the last day"
    return "passed %d day(s) ago" % -count


def anchor_phrase(anchor, what):
    if anchor == END_OF_MONTH:
        return "counted from the end of the month of %s" % what
    return "counted from the date of %s" % what


def part_phrase(part_month):
    if part_month == PART_FULL:
        return "a part of a month counts as a full month"
    return "a part of a month is ignored, only completed months count"


def emit(text):
    """Print, falling back to plain ASCII on consoles that cannot show a character."""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("ascii", "replace").decode("ascii"))


# ----------------------------------------------------------------------------
# today
# ----------------------------------------------------------------------------

def run_today(_args):
    today, moment = india_today()
    return {
        "tool": "fast-ds-check due_dates.py today",
        "india_date": iso(today),
        "utc_offset": "+05:30",
        "derived_from_utc": moment.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def text_today(result):
    return "\n".join([
        result["india_date"],
        "India date (UTC%s), from the system clock reading %s."
        % (result["utc_offset"], result["derived_from_utc"]),
        "If the computer's clock is wrong, this date is wrong. Ask the person when in doubt.",
    ])


# ----------------------------------------------------------------------------
# window
# ----------------------------------------------------------------------------

def run_window(args):
    closing = parse_date(args.closing_date, "--closing-date")
    opening = parse_date(args.opening_date, "--opening-date") if args.opening_date else None
    today = parse_date(args.today, "--today") if args.today else india_today()[0]
    if opening and opening > closing:
        raise InputError("--opening-date is after --closing-date")
    if opening and today < opening:
        status = "not-yet-open"
        summary = "The window opens in %d day(s), on %s." % (days_between(today, opening), iso(opening))
    elif today <= closing:
        status = "open"
        left = days_between(today, closing)
        if left == 0:
            summary = "Today is the closing date."
        else:
            summary = "%d day(s) left after today. The closing date, %s, is counted." % (left, iso(closing))
    else:
        status = "closed"
        summary = "The closing date, %s, passed %d day(s) ago." % (iso(closing), -days_between(today, closing))
    return {
        "tool": "fast-ds-check due_dates.py window",
        "inputs": {
            "opening_date": iso(opening) if opening else None,
            "closing_date": iso(closing),
            "today_india": iso(today),
            "today_source": "argument" if args.today else "system clock",
        },
        "status": status,
        "days_to_closing": days_between(today, closing),
        "summary": summary,
        "notes": [
            "This compares dates only. It treats the closing date itself as a day on which a declaration can still "
            "be made. Check that against the words quoted for R1 in the rules sheet.",
            "Look in the rules sheet for any later notification that changes the closing date (R1).",
            "Portals can be slow on a last day.",
        ],
    }


def text_window(result):
    inputs = result["inputs"]
    lines = ["Scheme window (dates from R1 in the rules sheet)", ""]
    if inputs["opening_date"]:
        lines.append("  Opening date     %s" % inputs["opening_date"])
    lines.append("  Closing date     %s" % inputs["closing_date"])
    lines.append("  Today in India   %s (from the %s)" % (inputs["today_india"], inputs["today_source"]))
    lines.append("  Status           %s" % result["status"].replace("-", " "))
    lines.append("  %s" % result["summary"])
    lines.append("")
    lines.append("Note")
    lines.extend("  %s" % note for note in result["notes"])
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# schedule
# ----------------------------------------------------------------------------

def assess_payment(paid, amount, received, normal_last, outer, opts):
    """Place an intended payment date in the timeline of one case."""
    entry = {"date": iso(paid)}
    if paid < received:
        entry.update({
            "position": "before-order",
            "summary": "%s is before the order date used in this case (%s)." % (iso(paid), iso(received)),
        })
        return entry
    if paid <= normal_last:
        entry.update({
            "position": "normal-period",
            "months_charged": 0,
            "summary": "%s is in the normal payment period (on or before %s). No interest is computed."
                       % (iso(paid), iso(normal_last)),
        })
        if amount is not None:
            entry.update({"interest": "0.00", "interest_before_rounding": "0", "total_with_interest": money(amount)})
        return entry
    if paid > outer:
        entry.update({
            "position": "after-outer-limit",
            "summary": "%s is after the outer limit computed here (%s). Read R14 in the rules sheet for what the "
                       "documents say about a payment after that date." % (iso(paid), iso(outer)),
        })
        return entry
    charged, completed, has_part = count_delay(
        normal_last, paid, opts["pay_anchor"], opts["part_month"], opts["further_months"])
    delay_words = "%d completed month(s)%s after %s" % (completed, " and a part of a month" if has_part else "",
                                                       iso(normal_last))
    entry.update({
        "position": "further-period",
        "months_charged": charged,
        "delay": delay_words,
        "summary": "%s is in the further period (after %s, on or before %s). Delay: %s. Months charged: %d (%s)."
                   % (iso(paid), iso(normal_last), iso(outer), delay_words, charged, part_phrase(opts["part_month"])),
    })
    if amount is not None:
        interest = amount * opts["interest_percent"] * charged / Decimal(100)
        entry.update({
            "interest": money(interest),
            "interest_before_rounding": trim(interest),
            "total_with_interest": money(amount + interest),
            "interest_working": "%s x %s / 100 x %d month(s) = %s"
                                % (money(amount), trim(opts["interest_percent"]), charged, money(interest)),
        })
    return entry


def build_case(name, label, received, opts, today):
    normal_last, normal_working = period_end(received, opts["pay_months"], opts["pay_anchor"], "the order in Form 2")
    outer = step(normal_last, opts["further_months"], opts["pay_anchor"])
    if opts["pay_anchor"] == END_OF_MONTH:
        outer_working = ("%s plus %d month(s), month end to month end, is %s"
                         % (iso(normal_last), opts["further_months"], iso(outer)))
    else:
        outer_working = ("%s plus %d month(s), same day of the month, is %s"
                         % (iso(normal_last), opts["further_months"], iso(outer)))
    case = {
        "name": name,
        "label": label,
        "form2_date": iso(received),
        "normal_last_date": iso(normal_last),
        "normal_working": normal_working,
        "normal_days_left": days_between(today, normal_last),
        "outer_limit": iso(outer),
        "outer_working": outer_working,
        "outer_days_left": days_between(today, outer),
    }
    if opts["intimation_by"]:
        due = outer if opts["intimation_by"] == INTIMATION_OUTER else normal_last
        case["intimation_latest_date"] = iso(due)
        case["intimation_days_left"] = days_between(today, due)
    if opts["pay_date"]:
        case["payment"] = assess_payment(opts["pay_date"], opts["amount"], received, normal_last, outer, opts)
    if opts["instalments"]:
        payments = []
        for day, principal in opts["instalments"]:
            payment = assess_payment(day, principal, received, normal_last, outer, opts)
            payment["principal"] = trim(principal)
            payments.append(payment)
        case["instalments"] = payments
        if all("interest_before_rounding" in payment for payment in payments):
            total_interest = sum(Decimal(payment["interest_before_rounding"]) for payment in payments)
            case["instalment_interest_total"] = money(total_interest)
    return case


def run_schedule(args):
    form1 = parse_date(args.form1_date, "--form1-date")
    form2 = parse_date(args.form2_date, "--form2-date") if args.form2_date else None
    form3 = parse_date(args.form3_date, "--form3-date") if args.form3_date else None
    pay_date = parse_date(args.pay_date, "--pay-date") if args.pay_date else None
    instalments = sorted(parse_instalment(value) for value in args.instalment or [])
    today_given = bool(args.today)
    today = parse_date(args.today, "--today") if today_given else india_today()[0]
    opts = {
        "order_months": parse_months(args.order_months, "--order-months"),
        "order_anchor": args.order_anchor,
        "pay_months": parse_months(args.pay_months, "--pay-months"),
        "pay_anchor": args.pay_anchor,
        "further_months": parse_months(args.further_months, "--further-months"),
        "interest_percent": parse_number(args.interest_percent_per_month, "--interest-percent-per-month"),
        "part_month": args.part_month,
        "amount": parse_number(args.amount, "--amount") if args.amount is not None else None,
        "pay_date": pay_date,
        "instalments": instalments,
        "intimation_by": args.intimation_by,
    }
    if form2 and form2 < form1:
        raise InputError("--form2-date is before --form1-date")
    if pay_date and pay_date < form1:
        raise InputError("--pay-date is before --form1-date")
    if pay_date and form2 and pay_date < form2:
        raise InputError("--pay-date is before --form2-date")
    unpaid = None
    if instalments:
        if opts["amount"] is None:
            raise InputError("with --instalment, give --amount as the total principal in Form 2")
        if instalments[0][0] < (form2 or form1):
            raise InputError("an --instalment is before the order or declaration")
        unpaid = opts["amount"] - sum(principal for _day, principal in instalments)
        if unpaid < 0:
            raise InputError("instalment principal exceeds the Form 2 amount")
    certificate_given = [args.certificate_months is not None, args.certificate_anchor is not None, form3 is not None]
    if any(certificate_given) and not all(certificate_given):
        raise InputError("--form3-date, --certificate-months and --certificate-anchor go together: give all three or none")
    if form3 and form3 < form1:
        raise InputError("--form3-date is before --form1-date")
    if form3 and form2 and form3 < form2:
        raise InputError("--form3-date is before --form2-date")
    if form3 and pay_date and form3 < pay_date:
        raise InputError("--form3-date is before --pay-date for the payment it reports")
    if form3 and instalments and form3 < instalments[-1][0]:
        raise InputError("--form3-date is before the final --instalment")

    order_last, order_working = period_end(form1, opts["order_months"], opts["order_anchor"], "Form 1")
    notes = []
    cases = []
    if form2:
        cases.append(build_case("actual", "Order in Form 2 dated %s" % iso(form2), form2, opts, today))
        if form2 > order_last:
            notes.append("The Form 2 date given is later than the latest date computed for the order (%s). "
                         "Check both dates against the documents." % iso(order_last))
    elif not form3:
        earliest = max(form1, today)
        if earliest <= order_last:
            cases.append(build_case(
                "earliest", "Earliest case: the order arrives on %s" % iso(earliest), earliest, opts, today))
            cases.append(build_case(
                "latest", "Latest case: the order arrives on the last day computed for it, %s" % iso(order_last),
                order_last, opts, today))
            if cases[0]["normal_last_date"] == cases[1]["normal_last_date"]:
                notes.append("Both cases give the same payment dates.")
            else:
                notes.append("The payment dates depend on when the order arrives. Plan on the earliest case and "
                             "run this again with --form2-date once the order is in hand.")
        else:
            cases.append(build_case(
                "earliest", "The latest date computed for the order has passed. If the order arrives today, %s"
                % iso(earliest), earliest, opts, today))
            notes.append("The latest date computed for the order (%s) has passed and no Form 2 date was given. "
                         "Ask the person to check the portal, and run this again with --form2-date." % iso(order_last))

    certificate = None
    if unpaid:
        notes.append("The entered instalments leave %s of the Form 2 principal unaccounted for." % money(unpaid))
    if instalments:
        notes.append("The total uses unrounded interest for each instalment, then rounds once to two decimal places "
                     "for display. The Form 3 manual shows whole INR amounts and gives no rounding method. "
                     "Check the portal figures against the challans (R14).")
    elif pay_date and opts["amount"] is not None:
        notes.append("The interest estimate assumes all the entered principal is paid on the stated date. "
                     "For split payments, enter each principal and its date with --instalment.")
    if form3:
        months = parse_months(args.certificate_months, "--certificate-months")
        if not form2:
            notes.append("Form 4 date withheld. Supply the Form 2 receipt date to check the payment and intimation deadlines.")
        else:
            actual = cases[0]
            last_intimation = actual.get("intimation_latest_date", actual["outer_limit"])
            final_payment = instalments[-1][0] if instalments else pay_date
            if final_payment and iso(final_payment) > actual["outer_limit"]:
                notes.append("Form 4 date withheld. The final payment falls after the payment outer limit. "
                             "Check the official order and portal status (R14).")
            elif iso(form3) > last_intimation:
                notes.append("Form 4 date withheld. The intimation falls after its computed deadline. "
                             "Confirm the accepted Form 3 and the position with the authority (R14).")
            elif unpaid:
                notes.append("Form 4 date withheld. Reconcile full payment with Form 2 and the challans.")
            else:
                last, working = period_end(form3, months, args.certificate_anchor, "the intimation in Form 3")
                certificate = {
                    "form3_date": iso(form3),
                    "months": months,
                    "anchor": args.certificate_anchor,
                    "latest_date": iso(last),
                    "working": working,
                    "days_left": days_between(today, last),
                }
                notes.append("The Form 4 date assumes full payment and an accepted, e-verified Form 3.")
                if not instalments:
                    notes.append("That date uses the Form 3 filing record. If you paid in parts, the earlier "
                                 "amounts and dates are needed to check the total interest against the challans.")
    notes.extend(CLOSING_NOTE)
    return {
        "tool": "fast-ds-check due_dates.py schedule",
        "inputs": {
            "form1_date": iso(form1),
            "order_months": opts["order_months"],
            "order_anchor": opts["order_anchor"],
            "form2_date": iso(form2) if form2 else None,
            "pay_months": opts["pay_months"],
            "pay_anchor": opts["pay_anchor"],
            "further_months": opts["further_months"],
            "interest_percent_per_month": trim(opts["interest_percent"]),
            "part_month": opts["part_month"],
            "amount": money(opts["amount"]) if opts["amount"] is not None else None,
            "pay_date": iso(pay_date) if pay_date else None,
            "instalments": [{"date": iso(day), "principal": trim(principal)} for day, principal in instalments],
            "intimation_by": opts["intimation_by"],
            "today_india": iso(today),
            "today_source": "argument" if today_given else "system clock",
        },
        "order": {
            "latest_date": iso(order_last),
            "working": order_working,
            "days_left": days_between(today, order_last),
        },
        "cases": cases,
        "certificate": certificate,
        "notes": notes,
    }


def text_schedule(result):
    inputs = result["inputs"]
    lines = ["Dates after Form 1 (every figure below was passed in; copy them from R14 in the rules sheet)", ""]
    rows = [
        ("Form 1 date", inputs["form1_date"]),
        ("Order in Form 2", "within %d month(s), %s"
         % (inputs["order_months"], anchor_phrase(inputs["order_anchor"], "Form 1"))),
        ("Form 2 date", inputs["form2_date"] or "not given"),
        ("Payment", "within %d month(s), %s"
         % (inputs["pay_months"], anchor_phrase(inputs["pay_anchor"], "the order in Form 2"))),
        ("Further period with interest", "%d month(s) after the normal last date" % inputs["further_months"]),
        ("Interest", "%s percent for each month of delay; %s"
         % (inputs["interest_percent_per_month"], part_phrase(inputs["part_month"]))),
    ]
    if inputs["amount"] is not None:
        label = "Total principal in Form 2" if inputs["instalments"] else "Principal for the payment date"
        rows.append((label, inputs["amount"]))
    if inputs["pay_date"]:
        rows.append(("Intended payment date", inputs["pay_date"]))
    rows.append(("Today in India", "%s (from the %s)" % (inputs["today_india"], inputs["today_source"])))
    width = max(len(label) for label, _value in rows)
    lines.append("Inputs")
    lines.extend("  %-*s  %s" % (width, label, value) for label, value in rows)
    lines.append("")
    order = result["order"]
    lines.append("Step 1. Order in Form 2")
    lines.append("  Latest date   %s   (%s)" % (order["latest_date"], days_phrase(order["days_left"])))
    lines.append("  Working       %s" % order["working"])
    for case in result["cases"]:
        lines.append("")
        lines.append(case["label"])
        lines.append("  Step 2. Payment without interest")
        lines.append("    Latest date   %s   (%s)" % (case["normal_last_date"], days_phrase(case["normal_days_left"])))
        lines.append("    Working       %s" % case["normal_working"])
        lines.append("  Step 3. Payment with interest, outer limit")
        lines.append("    Latest date   %s   (%s)" % (case["outer_limit"], days_phrase(case["outer_days_left"])))
        lines.append("    Working       %s" % case["outer_working"])
        if "intimation_latest_date" in case:
            lines.append("  Intimation of payment in Form 3")
            lines.append("    Latest date   %s   (%s)"
                         % (case["intimation_latest_date"], days_phrase(case["intimation_days_left"])))
        payments = [case["payment"]] if "payment" in case else case.get("instalments", [])
        for payment in payments:
            if "principal" in payment:
                lines.append("  Instalment: %s principal on %s" % (payment["principal"], payment["date"]))
            else:
                lines.append("  Intended payment")
            lines.append("    %s" % payment["summary"])
            if "interest" in payment:
                if payment.get("interest_working"):
                    lines.append("    Interest      %s" % payment["interest_working"])
                else:
                    lines.append("    Interest      %s" % payment["interest"])
                lines.append("    Amount with interest  %s" % payment["total_with_interest"])
        if "instalment_interest_total" in case:
            lines.append("  Sum of interest estimates on listed instalments: %s" % case["instalment_interest_total"])
    certificate = result["certificate"]
    if certificate:
        lines.append("")
        lines.append("Order certifying payment (Form 4)")
        lines.append("  Latest date   %s   (%s)" % (certificate["latest_date"], days_phrase(certificate["days_left"])))
        lines.append("  Working       %s" % certificate["working"])
    lines.append("")
    lines.append("Note")
    lines.extend("  %s" % note for note in result["notes"])
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# Command line
# ----------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="due_dates.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(dest="command", metavar="{today,window,schedule}")
    commands.required = True

    today = commands.add_parser("today", help="Print today's date in India from the system clock.",
                                description="Print today's date in India (UTC plus five and a half hours) from "
                                            "the system clock. The first line of the output is the date.")
    today.add_argument("--json", action="store_true", help="Print JSON instead of text.")

    window = commands.add_parser(
        "window", help="Say whether the scheme window is open and how many days are left.",
        description="Compare a day with the scheme window. Both dates come from R1 in the rules sheet.",
        epilog=RULES_SHEET_NOTE)
    needed = window.add_argument_group("required arguments")
    needed.add_argument("--closing-date", required=True, metavar="YYYY-MM-DD",
                        help="R1: the last date for a declaration, as quoted in the rules sheet, including any "
                             "later notification that changes it.")
    window.add_argument("--opening-date", metavar="YYYY-MM-DD",
                        help="R1: the commencement date quoted in the rules sheet.")
    window.add_argument("--today", metavar="YYYY-MM-DD",
                        help="The day to test. Defaults to today's date in India from the system clock.")
    window.add_argument("--json", action="store_true", help="Print JSON instead of text.")

    schedule = commands.add_parser(
        "schedule", help="Work out the dates that follow Form 1.",
        description="Work out the dates that follow Form 1. This script holds no scheme figures: every period, "
                    "starting point and rate comes from R14 in the rules sheet.",
        epilog="ANCHOR is event-date (the period runs from the date of the event) or end-of-month (it runs from "
               "the end of the month in which the event happened). HOW is counts-as-full or ignored. "
               "Without --form2-date the script shows an earliest and a latest case, because the payment dates "
               "depend on when the order arrives. For payments made in parts, run once for each payment, with "
               "--amount set to the part that was still unpaid at the normal last date. " + RULES_SHEET_NOTE)
    needed = schedule.add_argument_group("required arguments")
    needed.add_argument("--form1-date", required=True, metavar="YYYY-MM-DD",
                        help="Date the declaration in Form 1 was made, or the date planned for it. If the form was "
                             "filed again, use the date of the filing that counts (R15).")
    needed.add_argument("--order-months", required=True, metavar="N",
                        help="R14: months within which the order in Form 2 is to be communicated.")
    needed.add_argument("--order-anchor", required=True, choices=ANCHORS, metavar="ANCHOR",
                        help="R14: where that period starts, measured from Form 1. One of: %s." % ", ".join(ANCHORS))
    needed.add_argument("--pay-months", required=True, metavar="N",
                        help="R14: months allowed for payment without interest.")
    needed.add_argument("--pay-anchor", required=True, choices=ANCHORS, metavar="ANCHOR",
                        help="R14: where the payment period starts, measured from the order in Form 2. "
                             "One of: %s." % ", ".join(ANCHORS))
    needed.add_argument("--further-months", required=True, metavar="N",
                        help="R14: further months allowed for payment with interest, counted from the end of the "
                             "payment period. Use 0 if the rules sheet gives none.")
    needed.add_argument("--interest-percent-per-month", required=True, metavar="P",
                        help="R14: simple interest for each month of delay, in percent.")
    needed.add_argument("--part-month", required=True, choices=PART_CHOICES, metavar="HOW",
                        help="R14: how a part of a month of delay is counted. One of: %s." % ", ".join(PART_CHOICES))
    schedule.add_argument("--form2-date", metavar="YYYY-MM-DD",
                          help="Date of the order in Form 2, once it exists. Use the date the rules sheet says the "
                               "payment period runs from (R14). If the documents speak of both the date of the "
                               "order and the date it was received, and the two fall in different months, run "
                               "both and plan on the earlier result.")
    schedule.add_argument("--amount", metavar="A",
                          help="With --pay-date, the principal paid on that one date, excluding interest. "
                               "With --instalment, the total principal in Form 2 including amounts paid on time.")
    payments = schedule.add_mutually_exclusive_group()
    payments.add_argument("--pay-date", metavar="YYYY-MM-DD",
                          help="Date of a single payment. For payments on several dates, use --instalment instead.")
    payments.add_argument("--instalment", action="append", metavar="YYYY-MM-DD=PRINCIPAL",
                          help="Repeat for each payment, including on-time instalments. Enter principal only. "
                               "Give --amount as the total principal in Form 2.")
    schedule.add_argument("--intimation-by", choices=INTIMATION_CHOICES, metavar="WHEN",
                          help="R14: the date by which the rules sheet says the intimation in Form 3 is due. "
                               "One of: %s." % ", ".join(INTIMATION_CHOICES))
    schedule.add_argument("--form3-date", metavar="YYYY-MM-DD",
                          help="Date the accepted, e-verified Form 3 was filed after full payment. Give it "
                               "together with the two certificate arguments and the actual Form 2 date.")
    schedule.add_argument("--certificate-months", metavar="N",
                          help="R14: months within which the order certifying payment (Form 4) is to issue.")
    schedule.add_argument("--certificate-anchor", choices=ANCHORS, metavar="ANCHOR",
                          help="R14: where that period starts, measured from the intimation in Form 3. "
                               "One of: %s." % ", ".join(ANCHORS))
    schedule.add_argument("--today", metavar="YYYY-MM-DD",
                          help="The day to count from. Defaults to today's date in India from the system clock.")
    schedule.add_argument("--json", action="store_true", help="Print JSON instead of text.")
    return parser


RUNNERS = {
    "today": (run_today, text_today),
    "window": (run_window, text_window),
    "schedule": (run_schedule, text_schedule),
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
