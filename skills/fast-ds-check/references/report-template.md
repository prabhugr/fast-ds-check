# Report template

Give the person a short answer in the chat. For a case with a possible gap, include a report showing the returns checked, what the supporting records say and which filing options fit the facts. Offer to save it as `fast-ds-check-report.md` in the working folder (`fast-ds-check-work/`) and write the file only after the person agrees.

Use the section numbers and headings below for the full report so the reader can follow its references.

## Contents

1. Formatting rules
2. Wording for each verdict
3. Chat summary
4. Full report

## 1. Formatting rules

- Match the length to the case. A person with nothing foreign gets the short form in section 3 and nothing more unless they ask. The full report is for a case with a gap, or one that could have a gap.
- Lead with the preliminary finding. Tell the person which year and item it concerns, whether FAST-DS may apply, and what supports that conclusion.
- Use plain words. Explain a term the first time it appears, for example "Schedule FA, the part of the return that lists foreign assets".
- Give every amount with its currency. Show every conversion with the rate as published, both currency units, the number of units it prices, its date and its source. For a rate that was looked up during the run, add the address, the date it was read and who read it. Where the documents leave two readings of the cost, give the range and the reading behind each end.
- Keep quotes short and exact, inside quotation marks, each with its source id and locator. Put your own summary outside the quotation marks.
- List the rules that the verdict, each figure and each date rest on. Rules you read along the way and did not use stay out of the table. Where you can run it, take the rows from `scripts/verify_rules.py --only <ids> --table`, so that no quote is retyped.
- Show how each quotation was checked: confirmed live, previously downloaded official copy (with retrieval date), confirmed in archived copy (with the capture date), confirmed in a copy the person supplied, snapshot only (with the snapshot date), or changed. A rule that you read in an official document during the run and that the snapshot does not hold carries the status that fits how the document was obtained, with the words "outside the snapshot". For a snapshot-only rule, add the official link the person can open to check it. For a changed rule, show the snapshot words and the official words, and say that the official words were applied.
- Say what the rules rest on, in words that are true for this run: "official documents read on [date]" when they were fetched or opened, "the rules snapshot dated [date], which was not re-checked in this chat" when they were not, or both where some rules were re-checked and others were not.
- Write "not verified" beside any rule that `decision-flow.md` marks that way, and "self-declared" beside any fact that rests on the person's word alone. For every other fact, cite the record: the return or statement, with the file and page or the portal page and the date read.
- Draw no legal conclusion beyond the quoted words. Useful phrases are "the text says", "the text is silent on this" and "the sources differ".
- Keep the tone voluntary. Describe what each route covers and what it leaves open. The person chooses.
- Mask identifiers such as PAN, account numbers and plan numbers. Show the last four characters at most, and name other people by role.
- Write dates with the month as a word, and say that the run date is in India time.
- Use the category labels that the official documents use, and quote the Act's words from R5.
- Show the commands and the output of `scripts/amounts.py` and `scripts/due_dates.py` wherever a figure or a date comes from them. Without the scripts, show the arithmetic step by step.
- Keep a section in place when it has nothing to report, and write one line that says so.

## 2. Wording for each verdict

Use the label exactly as written and describe it as a preliminary finding. Adapt the matching sentence below to the evidence actually supplied. If the person described a holding or return from memory, attribute it to their answers. Use figures from the rules sheet and the facts tables.

| Label | Model sentence |
|---|---|
| NO GAP FOUND | "For [items and years], [what the supporting records show] matches [what the return reported or what the reporting rule required]. The check found no gap to address through FAST-DS for those items." |
| SCHEME NOT AVAILABLE | "The check found [gap] for [year]. FAST-DS is unavailable for this item because [reason under the cited rule]. [Other option supported by the sources, or question still open]." |
| DECLARATION INDICATED | "Your records show [gap] for [year]. A voluntary FAST-DS declaration is worth considering because it would cover [specific item] and the other routes we checked leave [issue] open. [Supported cost and deadline, or what is still needed to estimate the cost]." |
| ANOTHER ROUTE MAY COVER IT | "Your records show [gap] for [year]. Under [source], [route] could address [specific issue]. [State what it leaves open and how it compares with a FAST-DS declaration, identifying any unresolved eligibility or cost]." |
| CANNOT CONCLUDE YET | "[Missing fact, document or rule] would change whether FAST-DS applies. If [first possibility], [finding]. If [other possibility], [finding]. [Specific record or source] would settle this." |

When the person had nothing foreign at all, the first model becomes: "You told me you had no asset, account or income outside India in any year, so the scheme has nothing to apply to." If a material screening answer is missing, ask for it. Use CANNOT CONCLUDE YET when giving a finding before it is answered.

## 3. Chat summary

**Short form, for a person with nothing foreign.** Four or five lines and no full report:

```
**NO GAP FOUND**
[The model sentence for nothing foreign. It rests on your answers, because no record was checked.]
- The scheme's window: [closing date from R1, with its status and the days left].
- [If a message from the department started this: what kind of message it is, and where the person can see the foreign information the department holds about them.]
If you later find an overseas account, employer shares or foreign income, run the check again with those details.
```

**Standard form, for every other case.** About twelve lines for a simple case, and more where there are several gaps or two readings of the cost. Drop a line that does not apply. Write CANNOT CONCLUDE YET without the confidence bracket, because its model sentence already says where the facts point.

```
Preliminary finding: **[VERDICT LABEL]** (confidence: [high, medium or low])
[Model sentence for the label. One more sentence with the main reason.]
- Gap: [assets or income, and the years]
- Scheme: [open until date, days left; or closed on date; or not available, with the gate]
- Cost if you declare: [amount with currency, or the range with the reading behind each end], payable by [date, or the earliest and latest dates the rules give]
- Other routes: [route, what the official text says it covers, its last date]
- Sources: [retrieval method and date for material quotes; rules or figures still to verify]
- Messages and proceedings: [any notice, message or proceeding the person reported, or drop the line]
- Open items: [facts not known, not yet asked or self-declared, or "none"]
- Next step: [the record to check or the filing option to consider for the affected year]
Based on [official documents read on run date, India time; or the rules snapshot dated date, not re-checked in this chat].
```

**Claims the person brought.** When the person quotes an article, a message, an adviser or another AI answer, add one line for each claim under the summary. This block sits outside the twelve lines, so a reply that carries it can run longer. Keep each line to the claim, the official words and the result.

```
Claims you asked about:
1. "[the claim, in the person's words]" - [matches, differs, the text is silent, or the sources differ]: "[short official quote]" ([S-id and locator], [R-id], [status]).
```

Results mean the following. "Matches": the official words say the same thing. "Differs": the official words say something else, and the quote shows it. "The text is silent": no official document read in this run addresses the point, so the claim stays unsupported. "The sources differ": two official documents word the point differently, and both quotes are shown.

## 4. Full report

Replace every placeholder in square brackets. Add rows as needed.

```markdown
# FAST-DS Check

Prepared on [run date, India time], from [official documents read on that date; or the rules snapshot dated date, not re-checked in this run] and facts you [confirmed on date; or gave in your message, not yet confirmed].

## 1. What the check found

**[VERDICT LABEL]** - confidence [high, medium or low], because [one or two reasons]. [For CANNOT CONCLUDE YET, write the label alone.]

[State the year, the affected holding or income, and the decision to review. Distinguish the documented facts from the tax interpretation.]

## 2. Basis

Run date in India: [date]. Rules snapshot dated: [date].

| Source | Document | How obtained | Read or captured on |
|---|---|---|---|
| [S-id] | [title] | [official site; archived copy of the official address; supplied by you; or missing] | [date] |

- Rules check, counting the rules applied in section 5: [number] confirmed live, [number] previously downloaded, [number] confirmed in archived copy, [number] confirmed in a copy you supplied, [number] snapshot only, [number] changed.
- New scheme items on the official pages: [each item with its date and what it changes; "none found"; or "not looked for, because the official pages were not read in this run"].
- Other items on the news page dated since the snapshot: [number read, and any that touches a date, an amount or a limit; or "none"; or "not looked for"].
- Sources missing: [S-ids and the rules that depend on them, or "none"].
- Differences between sources: [short note with both quotes, or "none found"].

## 3. Your facts as understood

Residential status by year: [status for each year] ([evidence]).

Messages and proceedings: [any message, notice, assessment, search or other proceeding the person reported, with dates and the provision quoted, or "none reported"] ([evidence]).

Assets (from T1):

| Id | Asset and country | Held | Source of funds | Evidence |
|---|---|---|---|---|
| [AS1] | [type, country, reference masked] | [from] to [to, or "still held"] | [source] | [return or statement with its reference, or self-declared] |

Reporting, income and values (from T2, T3 and T4):

| Year | Asset or income | Held or earned | What the return showed | Value used, with currency and basis | Evidence |
|---|---|---|---|---|---|
| [year] | [AS-id or income type] | [yes, no or part] | [schedule entry, or "not shown"] | [value] | [return or statement with its reference, or self-declared] |

## 4. The gap, year by year

| Year | Asset or income | Gap type | Return form, kind and date furnished | Belated filing or revision available |
|---|---|---|---|---|
| [year] | [AS-id or income type] | [type from the decision flow] | [form, kind and date, or no return filed] | [route and last date, closed, or not verified] |

[Or one line: "No gap found in the years checked: [years]."]

## 5. Rules applied

| Rule | What it says | Exact words | Source and locator | Status |
|---|---|---|---|---|
| [R-id and short name] | [value or plain statement] | "[short quote]" | [S-id; section, rule or question; page] | [confirmed live; previously downloaded on date; confirmed in archived copy, captured on date; confirmed in a copy you supplied; snapshot only, snapshot dated date; changed; or not verified] |

- Before using a figure: [identify the quoted amount or rate, any unit conversion, and how it applies to this case].
- Snapshot only: [R-id] - to check it yourself, open [official link from the registry] and look for the quoted words.
- Changed: [R-id] - the snapshot said "[quote]". The official text now says "[quote]". The official words were applied.

Claims you asked about: [leave this part out when the person brought no claim]

| Claim, in your words | What the official text says | Exact words | Source, locator and rule | Result |
|---|---|---|---|---|
| "[claim]" | [plain statement] | "[short quote]" | [S-id; locator; R-id; status] | [matches; differs; the text is silent; or the sources differ] |

## 6. Routes compared

| Route | What the official text says it covers | What it leaves open | Cost | Last date | How explicit |
|---|---|---|---|---|---|
| [route] | [gaps reached, with quote and source id] | [what stays outside its words] | [amount with currency, or "none stated"] | [date] | [explicit, silent, or sources differ] |

[Where a limit or threshold is close: the table of readings from section 4 of the decision flow.]

## 7. Cost and dates if a declaration is made

[If the scheme is closed or not available, say so in one line and leave the rest of this section out.]

- Category of each item: [item] - [label used in the official documents] - "[quote from R5]".
- Scheme value of each item: [basis under R8, value in its own currency, rate with its date and source under R9, value in rupees].
- Amount payable: [amount with currency].
- Dates after Form 1: [each step with its date].
- What a declaration gives: "[quote from R11]".
- Payments and completed assessments: "[quote from R12]". Correcting Form 1: "[quote from R15.6 to R15.8]". Items left out of the form: "[quote from R16]".

Working (keep the command and the input, working and result lines of each output, and leave the standing notes out):

    [amounts.py command and its output]
    [due_dates.py command and its output]

## 8. What would change this result

1. [fact or reading] - assumed: [assumption] - if different, the result moves to [label].

## 9. Open items and anything not verified

- Facts not known: [item, and the record that would settle it]
- Facts not yet asked: [question, and what turns on the answer]
- Facts that are self-declared: [item]
- Rules that are snapshot only or not verified: [R-id, and the official link to check]
- Points where the sources differ or are silent: [point, with the quotes]

## 10. Your next steps

- Read the official page for the scheme: [link for S1 from the registry].
- If you choose to declare: [where Form 1 sits on the portal, from S4], [last date], [records to keep ready]. You submit the form, e-verify it and make the payment yourself. If you find an error during the filing window, you can replace Form 1 before the department issues Form 2 (R15.6 to R15.8). Payments under the scheme are non-refundable (R12.3).
- If you choose another route: [what it involves, and its last date].
- [If useful, identify the year and the specific return schedule, statement page or calculation the person can share with their chartered accountant (CA) to confirm a filing decision. Omit this line when there is nothing to confirm.]

## 11. Notice

This preliminary finding uses [official documents read on date or the rules snapshot dated date] and the records listed above. A declaration under the scheme is voluntary.
```
