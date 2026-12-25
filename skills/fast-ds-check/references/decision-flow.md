# Decision flow

This file turns two things into a verdict: the rules sheet for this run, and the facts tables the person confirmed. It carries no dates, amounts, limits or thresholds. Take every figure from the rules sheet, where it sits beside its quote, source and status.

The file describes the structure of the scheme as it stood when the skill was reviewed. If an official document says something different, follow the document and tell the person about the difference.

## Contents

1. Inputs
2. Working names
3. The flow, steps A to G
4. Near a limit or threshold
5. Confidence
6. What would change this
7. Boundaries
8. Worked skeleton

## 1. Inputs

Have all of these before you decide anything:

- **The rules sheet.** Read the dated entries with the verifier results. Report the provenance of the source text: official document opened or fetched during this run, matched in downloaded copy with retrieval date, archived copy with capture date, supplied copy with its origin, or snapshot only with snapshot date. Only claim a live check for a document actually retrieved from its official address during this run. Mark a change after reading the current official text.
- **The facts tables** from `questionnaire.md`: T1 Asset register, T2 Reporting grid, T3 Foreign income grid, T4 Values, and the Open items list, confirmed by the person where they were there to confirm them. Facts can arrive as answers, pasted text, files, screenshots, or pages of the official portal in a session the person signed in to. Each fact carries the evidence mark from `documents.md`: backed by a record (a filed return or an issuer's statement, in any of those forms) or self-declared.
- **Today's date in India**, from `scripts/due_dates.py`.

Ask the person to confirm the facts tables, because most wrong verdicts start from a wrong fact. Where they set out their facts clearly in one message and cannot be asked, go on with the facts as stated (step G, rule 2).

Treat each rule by its status:

- **Quote matched.** Read the passage in context. Check that its conditions fit the case and that each figure and unit used in a calculation has support. Review values flagged by the verifier against the official text. Keep an unsupported figure out of the calculation and explain how that missing figure affects the result.
- **Snapshot only**: apply the snapshot, say so, give the snapshot date, and give the person the official link to open so they can check the rule themselves. Section 5 caps the confidence.
- **Changed**, or the check could not find its quote: re-read the rule in the official document, with `rule-map.md` as the guide. Apply the official words. Where they differ from the snapshot, tell the person what changed and redo any step that used the old words.
- **Outside the snapshot**: when the facts need a rule the snapshot does not hold, read it from the source with `rule-map.md`.

Read every scheme item that the check lists as `NEW` on the official pages, and the titles of the items it lists as `LATER`, before you rely on a date, an amount or a limit. A later notification can change a rule while the older document stays as it was.

A rule is "not verified" when the check could not find its quote, or it lies outside the snapshot, and you could not read the passage in the official source yourself. Record the result of any step that depends on it as "not verified", add it to the Open items list, and carry on with the steps that do not depend on it. Leave the value blank. A figure taken from memory or from an article can cost the person a penalty or a needless payment.

## 2. Working names

**Two categories.** The Act sets out two kinds of declaration (R5). This file uses working names for them:

- *Unexplained or untaxed*: a foreign asset whose source of investment the person cannot explain, or explains in a way an officer finds unsatisfactory; or foreign income that was chargeable to tax in India and was not offered to tax.
- *Explained but unreported*: a foreign asset bought from income earned abroad while the person was non-resident, or from income already offered to tax in India, and left out of the relevant schedule of the return.

In the report, quote the Act's words from R5 and use the labels the official documents use.

**Three kinds of value.** Keep them apart, because each rule tests its own:

- *Scheme value*: worked out under R8 and R9 as on the valuation date in R2. It feeds the limits and the amount payable.
- *Relief value*: the value that the threshold in R18 is tested on, with the exchange-rate rule written beside that threshold.
- *Return value*: the figures the return schedule asks for (R25). Use them only to see what a return showed.

**Gap.** A difference between what the person held or earned abroad in a year and what the return for that year showed.

## 3. The flow

Work through steps A to G in order. Keep a short note of each result with the R-id, the quote and the status behind it. The report needs them.

### Step A. Is there anything foreign

Uses: Screening, T1, T3, R25, R20.

Use the five screening questions to identify foreign assets, accounts, interests, signing authority, foreign income and any departmental message. Step A can return NO GAP FOUND only after the answers rule out these items across the years reviewed. A confirmed general reminder can be handled as described in the questionnaire. State that this result rests on the screening answers and identify any records checked.

If a screening answer that could change the result is missing, ask for it. If giving an interim brief, use CANNOT CONCLUDE YET. A message naming an asset or income is evidence to investigate. Confirm ownership and year with the records before treating it as a gap.

If R25 is not verified, use the words of the reporting-penalty sections recorded for R20, which state who is covered.

### Step B. Find the gaps

Uses: T1, T2, T3, Block A, Block D, R25, R20, R4, R1, R19.

1. **Years and residential status.** List every year with a foreign holding or income. For each year, record the residential status claimed and two separate findings: whether Schedule FA applied to the holding (R25.4 to R25.6) and whether the income could be chargeable in India (R25.53). A Schedule FA exemption leaves the income check open. Ask for the distinction between ordinarily resident and not ordinarily resident when the return or answer only says resident. Record unsettled status or chargeability as an open item.
2. **Assets.** Where Schedule FA applied, match each holding, including a sold or closed holding, to the period printed in the applicable table and compare it with the rows filed. Check the return's general foreign question against its own period (R25.3 and R25.12 to R25.15). A difference between the two periods can explain a Yes answer alongside an empty table. Record any open question about completing the form separately. Count an omitted asset only with evidence it belonged in the relevant table for that period. For earlier years look at the filed form or the official form for that year. If the applicable period cannot be established and changes the result, record it as unresolved.
3. **Income.** Check every T3 income item across all listed years, including years without a Schedule FA duty. Determine year, place of first receipt and accrual, residential status and whether the circumstances in R25.53 apply. For a resident who was not ordinarily resident, ask whether the income came from a business controlled in India or a profession set up in India. Compare the chargeable income with what the return included. Where the evidence or applicable tax treatment is incomplete, identify the tax question that still needs an answer.
4. **Name each gap** with one of these types:
   - *Asset left out*: held in the period and absent from the schedule.
   - *Wrong or partial particulars*: shown in the schedule, but in the wrong table or with a wrong value, date or quantity. Read what R4 and R5 say before you treat this as a ground. If the texts do not address it, record "silent".
   - *Income left out*: chargeable foreign income that the return did not offer to tax.
   - *No return filed*: record the year and quote R20.14. Add an open item on whether a return was required for that year, because the provisos that R20.14 refers to are outside the source list.
   - *Form without the schedule*: if a holding had to be reported for that period and the return used had no relevant schedule, record the form and the omission. Apply R25 to check the person's status, the form's rules and the applicable reporting period first.
5. **Mark two things for each gap year**: whether the return was furnished before the commencement date in R1.4, and whether the year is still open to revision (R19.7, R19.8, R19.20). Steps C and F need both.

If all material questions about asset reporting and income chargeability have been answered and neither check finds a gap, give NO GAP FOUND for the records and years reviewed. An unresolved fact or rule that could establish a gap requires CANNOT CONCLUDE YET. A general instruction to fill Schedule FA does not establish an omitted A3 holding outside the table’s printed period.

If R25 is not verified, the reporting period is unknown. Record each affected year as "not verified" and go to step G.

### Step C. Is the scheme available

Uses: R1, R2, R3, R4, R6, R7, R8, R9, R10, R11, R16, R17, R23, R24, Block A, Block G, T4.

Test five gates in this order. Record pass, fail or not verified for each, with the quote. A gate can fail for one item and pass for another. Carry the items that pass into step D and keep the others for the report.

1. **Window (R1.6 to R1.9).** Compare today's date in India with the closing date, and check S1, S2 and S12 for a later notification. `scripts/due_dates.py` gives the days left. After the closing date, with no extension found, this gate fails for every item. If R1 is snapshot only, say that the closing date may have moved since the snapshot date and give the link for S1.
2. **Person (R3).** Apply the definition in the Act's words (R3.1 to R3.4). The Act says "the previous year" and names no year (R3.1 Note). The portal FAQ looks at the year in which the income arose or the asset was acquired (R3.6), the CBDT FAQ speaks of a person's present status (R3.7), and the Act's Table names a person who was non-resident for a period and later became resident (R3.10). Record the person's status for the latest previous year and for each year of acquisition or income, then test each reading. The gate passes when the person falls within the definition on every reading, or within a case the documents name in terms (R3.9 to R3.11). Where the readings give different results and no named case fits, treat the gate as unsettled for that item. For a joint holder or a signing authority, use R23. For an entity, or for someone acting for a person who has died, use R24.
3. **Grounds (R4.3 to R4.5).** Match each gap to one of the grounds in the Act's words, and note the last year the scheme reaches (R4.1, R4.2, R11). A gap that matches none of the grounds fails this gate. Take it to step F. Ground (b) is worded for a return furnished before the commencement date, and the documents are silent on a return furnished on or after that date (R4.4 Note). Treat the gate as unsettled for a gap that rests on such a return alone. An asset that an earlier return also left out passes on that earlier return.
4. **Exclusions (R10, Block G).** Test each situation the Act names against the person's answers. Where an FAQ names a further situation, record it with its quote and mark it as FAQ wording. If only FAQ wording shuts an item out, show both texts and treat the gate as unsettled for that item. For pending proceedings, a search or a survey, apply what R10 and R11 say in their own words.
5. **Limits (R6, R7).** This gate needs the category of each item, so finish it after step D. Work out the scheme value of each item the way R8 says for its type and convert it under R9. Some asset types are valued on a basis that differs from the balance or market price on a statement, so read the clause before you take a figure from T4. For an asset other than a bank account that was transferred before the valuation date, use R8.30. A closed bank account stays under R8.20 to R8.22. Apply the double-counting rule (R8, R17) and the joint-holder rule (R23) where the facts call for them. Total the items in each category with `scripts/amounts.py` and compare each total with its limit. If a total is over its limit, apply what the rules sheet records for that case. If the person asks about declaring part of their holdings to stay under a limit, quote R16 and the limits rule and leave the point to a professional.

When a gate fails for every item, the verdict is SCHEME NOT AVAILABLE. Name the gate and quote the rule, and record the gates after it as "not reached". Then run step F, because the person still needs to know what the documents provide outside the scheme.

**Rates.** R9.4 records the US dollar rate. R9.10 records other currencies from the RBI archive. Pass the complete quoted rate token, including any `/N`, to `amounts.py convert --rate`, or pass the price and quoted quantity separately with `--rate` and `--rate-per`. Carry the unit through reverse conversions. For a non-dollar currency in the table, identify the rate date as a working assumption under R9.4 and R9.10. For an unlisted currency use R9.6 and R9.7 when applicable. Record the source and date of the quote and who looked it up.

When a value cannot be worked out in the run, because a rate, an index or a valuer's figure is missing, record it as "not worked out" and name the missing input. Where a limit depends on it, show the figure at which the limit would be crossed, so that the person can see how close the case is. `scripts/amounts.py total` prints the gap to the limit in rupees, and `scripts/amounts.py convert` turns that gap into the foreign currency. A limit that cannot be tested leaves scheme eligibility and pricing open for the affected items. Continue to step F to assess any independent route whose conditions are known.

If a gate remains unresolved, mark that scheme question CANNOT CONCLUDE YET and still check the other routes. Show an independently established revision route even when the optional scheme calculation still needs more information.

### Step D. Which category

Uses: R5, R7, R8, R15, R17, R24, Block E.

1. Take the source of funds for each item from Block E, with its evidence: income taxed in India, income earned abroad while non-resident, a gift or an inheritance, money the person cannot explain, or a mix.
2. Place each item in a category using the Act's words (R5). Quote the entry of the Table you rely on. If a source of funds fits neither entry in so many words, such as a loan, read R5.11 to R5.14 and R3.11 first, which record how the FAQs place some of these cases. Where only an FAQ places the item, quote it beside the Act's words and mark the category as FAQ wording. Where nothing places it, say that the text is silent and add it to the Open items list.
3. **Mixed source.** R17 covers an asset bought partly from untaxed money. Follow its words. Do not split an asset between categories on your own reasoning.
4. **Income from an explained asset.** The asset and its untaxed income can sit in different categories. R17.6 has the official example.
5. **Credited interest and new purchases.** For the Q.68 facts, treat deposits from post-tax funds as explained, record the resident-year interest separately and assess the revised-return route in R19.1 to R19.8. A credit of interest alone supplies no basis for a whole-account Category A calculation. For dividends or interest used to buy new securities, trace each purchase and its funding. Apply R17.1 to the particular asset bought with mixed funds if the facts fit Q.70. List any acquisition whose funding remains unclear and the records needed to trace it.
6. **Both categories in one case.** Take from R15 and R17 whether one form carries both, and whether an asset declared in one category needs a second entry in the other.
7. **How many times the amount is paid.** R7, R15 and R17 say how the amount applies across several assets and several years. Use those words. Multiplying by assets or by years without them gives a wrong cost.
8. **Gifts, inheritance, heirs.** Use the cost that R8 gives for an asset received this way, and R24 for who may declare.
9. **Evidence.** The explained category depends on showing the source. When the source is self-declared, say that the category rests on it and lower the confidence.

If R5 is not verified, stop at CANNOT CONCLUDE YET. The category drives both the cost and the limit.

### Step E. Amount and dates

Uses: R6, R7, R11, R12, R13, R14, R15, R16, R22.

Run this step for the items that passed every gate. Work out the amount for an item whose limit gate is undetermined as well, and mark it as depending on that limit. When the window is closed, skip the step and say so.

1. Work out the amount payable for each category with `scripts/amounts.py`. Pass in the rates, the fee and the limits from the rules sheet. Run the script with `--help` first. Where step D left two readings, work out the amount under each and carry both into the report as a range.
2. Work out the dates that follow Form 1 with `scripts/due_dates.py`. Use the periods and interest rules in R14. For split payments, repeat `--instalment YYYY-MM-DD=PRINCIPAL` for each dated payment, including any principal paid on time. Enter only the principal portion of each payment. Reconcile principal and interest with the challans and the amounts the portal shows. Use a Form 4 due date only after the portal has accepted the e-verified Form 3.
3. Keep each command and its output. The report shows the working.
4. Record in one line each: what a valid declaration gives and under which Acts (R11), finality (R12), invalidity and the valuation tolerance (R13), one form and refiling (R15), partial declarations (R16), and credit for foreign tax (R22). These lines fill the declaration row of the routes table.

### Step F. Other routes

Uses: R18, R19, R20, R21, T2, T4.

Run this step for every gap, including a gap that failed a gate. These rules work year by year, so test each gap year on its own.

1. **Small-value relief (R18).** Work through these points for each gap year:
   - The statute's own words (R18.1 to R18.4): the asset types the proviso covers and those it leaves out, what the aggregate takes in, and the threshold.
   - Establish when the default occurred. For an earlier default apply the former bank-account test in R18.17 to the reporting penalties, using combined balances on the same dates throughout the previous year. Distinguish any separate question about the reach of later amendments (R18.5 and R18.10).
   - The exchange-rate rule in the Explanation (R18.6). It names the State Bank of India telegraphic transfer buying rate, and the source list has no address for it. Ask the person for the rate and where they read it, and mark it as supplied by the person. Without it, record the relief value as "not worked out" and show the figure at which the threshold would be crossed.
   - The prosecution sections (R18.8 to R18.10). Their amendment sits in S8, and the two India Code texts (S10 and S19) can differ.
   - What the relief switches off and what R20 leaves in place, such as tax and penalty on an unexplained asset or on untaxed income. See whether the proviso's words reach a gap that concerns income only.
   - Read R18.11 to R18.14 on the bank-account facts actually asked. Apply the statute’s coverage to qualifying shares and other movable assets. The FAQ gives no measurement method for shares. Record any uncertainty about valuation, timing or omitted income against the item it affects.
   - Where the statute does not say when the value is tested, use section 4 of this file.
2. **Correcting a return already filed (R19).** Confirm that the person filed an original or belated return eligible for revision under R19.8. Record which assessment year can still be revised and until when (R19.7, R19.8), what it costs (R19.10, R19.11), and what the portal says about earlier years (R19.20). Compare the facts of the FAQ example with the person's facts: residency history, the years that have gaps, the type of gap, and the source of funds. Say where their facts go beyond the example, including earlier years that are closed to revision.
3. **Belated and updated returns (R21).** Where no return was filed, check whether a first, belated return for that year is still available. Give its deadline, the effect of a completed assessment and its own late-filing fee (R21.11, R21.12). Check each earlier year separately (R19.20). For an updated return use R21.13 to R21.20. Distinguish what the return can report from its effect on a past default under the Black Money Act. Match the return type and timing to the relevant provision (R21.1 to R21.6) and identify any consequence the official texts leave open.
4. **No action (R20).** Record what the statute provides: the tax, the penalties, the prosecution sections, and the verb used for the officer's power. Report these as the text and give no view on how likely they are.

Then build the routes table with rows for a scheme declaration, small-value relief, a revised return, a belated or updated return, and no action. Identify the applicable years and deadlines for each ordinary filing route.

| Route | What the official text says it covers | What it leaves open | Cost | Last date | How explicit |
|---|---|---|---|---|---|
| [route] | [gaps reached, by asset and year, with quote and source id] | [gaps and consequences outside its words] | [amount with currency, or "none stated"] | [date from the rules sheet] | [explicit, silent, or sources differ] |

"Explicit" means the text states the result for facts like the person's. "Silent" means the text does not address them. "Sources differ" means two official documents word the point differently, and both quotes go in the report. When a route rests on an FAQ alone, say so in the second column.

### Step G. Choose the verdict

Apply these rules in order and take the first that fits.

1. **NO GAP FOUND.** Screening is complete and identifies nothing foreign, or every material asset and income question in step B has been reconciled. Identify the years and evidence reviewed. Missing answers that could change the finding belong under CANNOT CONCLUDE YET.
2. **CANNOT CONCLUDE YET.** Something is missing that could change which of the other labels applies: a deciding fact is "not known" or "not yet asked", a deciding rule is not verified, a gate is unsettled because the sources differ, or the texts are silent on whether the only gap is a ground. Name the missing item and what would settle it. Then say where the facts point so far, in the form "this leads to [label] if [fact or reading], and to [label] if [the other]", so the person can see what turns on the missing item. Give no confidence level with this label. Facts that the person gave clearly and has not yet confirmed do not block a verdict. Give it "on the facts as stated", and list the confirmation under open items.
3. **SCHEME NOT AVAILABLE.** A gap exists and a gate in step C failed for every gap. Name the gate, quote the rule, and set out what step F found. When the window is the only gate that failed, say so beside the label and lead with what step F found, because that is what the person can still act on.
4. **ANOTHER ROUTE MAY COVER IT.** The official texts expressly support an alternative on the known facts for each gap. If only the optional scheme price or limit is unresolved, label that figure or gate separately. Name what it addresses. For a reporting-penalty exception, describe any outstanding reporting duty and any separate income issue. Present the optional scheme terms alongside it.
5. **DECLARATION INDICATED.** An established gap meets the scheme gates and the review found no other applicable route for that gap. Explain why the scheme may fit this gap and what a declaration would cover. The person decides whether to file.

How to read these rules:

- State what each route addresses. Reporting-penalty relief concerns specified consequences of a reporting lapse. Identify the outstanding reporting duty and any taxable income in the findings. An ordinary correction does not itself incur the scheme fee. Where the facts match R19.1 to R19.8, lead with the revision route and show the scheme as an election.
- Use the applicable statute for asset coverage. Reserve “sources differ” for conflicting instructions on the same facts. An FAQ answering a bank-account question does not restrict a statutory test for other movable assets. State a measurement or timing question when it could change the outcome.
- If only some items are settled, report their findings individually. Use CANNOT CONCLUDE YET for the overall brief whenever a remaining fact or legal question could change its conclusion. If a settled gap independently supports discussing a declaration, identify that gap and describe the open items separately.
- When a gate fails for only some items, choose the label from the others only if their eligibility is independently established. In a case with both categories where one total exceeds its ceiling, R6.10 and R7.9 leave the other category’s availability open. Show both totals and the limit each was tested against. Use CANNOT CONCLUDE YET for the remaining scheme question, identify any ordinary return route independently available, and ask the person to have the mixed case reviewed before relying on a filing cost.
- Separate an undetermined gate from a failed one. Leave an unsettled item unpriced when its basis or value cannot be established.
- A deciding rule that is snapshot only still supports a verdict. Say that the verdict rests on the snapshot, and cap the confidence under section 5.
- "Indicated" describes the documents: they offer no other route that reaches every gap. The person still chooses.

## 4. Near a limit or threshold

This section applies to the category limits (R6, R7) and to the threshold in the small-value relief (R18).

1. List the readings the texts leave open. Common ones are the value basis (cost, market value, highest value in the year, closing value, total deposits), the date and source of the exchange rate, and what is added together (one asset, all assets of one type, all assets, each holder's share).
2. Work out the value under each reading with `scripts/amounts.py`. Keep full precision until the comparison.
3. Show a small table: the reading, the value with its currency, and the side of the line it falls on.
4. If every reading falls on the same side, state the result.
5. If a genuine unresolved measurement issue puts the same item on different sides, show the inputs and outcomes. If this changes the applicable route or scheme eligibility, mark that item CANNOT CONCLUDE YET and explain which measurement would settle the question.

Read what the tolerance in R13 applies to before you use it. Treat it as headroom over a limit only if its words say so.

Give a cost range only for supported alternatives that genuinely apply to the same facts. An explained bank account earning interest has its own treatment in R17.11 and R19.1 to R19.8.

## 5. Confidence

Give one level, with the one or two reasons that set it.

| Level | When |
|---|---|
| High | Every deciding provision has been read in context against current official material and applies to the documented facts. The supporting records reconcile and every deciding rate, unit and figure is supported. The sources agree, and the values remain clearly within or outside the relevant limits under the supported readings. |
| Medium | One material limitation remains, such as a dated downloaded copy whose currency could not be established, a snapshot-only rule, an unsupported factual assertion, or a value near the threshold that stays on the same side across supported readings. Name it. |
| Low | Multiple material limitations affect the evidence for an otherwise identifiable finding. Use CANNOT CONCLUDE YET whenever an open item could change that finding. |

The level describes confidence in the case finding. A quote match establishes only that the words occur in the source copy. Where supported readings lead to a range of costs, show that range independently of the confidence level.

"Deciding" means the verdict would change if the rule or fact were different. A rule that only frames the answer, such as the closing date quoted to a person with nothing foreign, is not deciding. "Near" means that a move of about 15 per cent in a price or an exchange rate would cross the line.

A snapshot dated today, or within a few days of the run, with no later scheme item known, is still "snapshot only". Say so, and let it count as one medium condition and no more.

A core source that is missing lowers the level only when a deciding rule rests on it. A verdict that rests on a snapshot-only rule is never high. Name each such rule in the report with the official link the person can open to check it. A rule marked changed takes the status of the official text you re-read. CANNOT CONCLUDE YET carries no level, whatever caused it: a missing fact, a rule that is not verified, or sources that differ. The line on where the facts point so far takes its place.

## 6. What would change this

List at most five items, the most likely first. Draw them from the Open items list, the self-declared facts, the snapshot-only rules, the splits found in section 4, and the routes marked "silent" or "sources differ". Give three things for each item: the fact or reading, what you assumed, and the verdict it would lead to if it were different.

Typical items are a fact (residential status in one year, the source of funds for one asset, a value on one date, a notice the person has received, an account not yet mentioned), a reading (the value basis for a threshold, or an FAQ that words a rule differently from the statute), and an event (a notification that moves the closing date, or a new set of FAQs).

## 7. Boundaries

- Stay with the scheme, the Black Money Act and the reporting rules in the registry. Reassessment under income-tax law, exchange-control rules and the tax law of the other country are outside this flow. Say so when the facts touch them.
- Where an order has already been passed under the Black Money Act, the routes against that order, such as an appeal or a rectification, and the payment of that demand are outside this flow. Say what R10 and R11 provide, and send the person to a professional without delay, because such routes carry their own time limits.
- Give no estimate of the chance that a gap will be noticed. The official texts carry no such figure, and a guess would turn a legal question into a gamble.
- Give no advice on selling, moving, closing or restructuring an asset to change the result.
- Where an FAQ and a statute differ, quote both and leave the legal question open.
- Keep the word "must" out of the verdict. The scheme is voluntary and the person chooses.
- Leave submitting, e-verifying and paying to the person. If they identify an error in a submitted Form 1, check the filing window (R1) and whether Form 2 has been issued (R15.6 to R15.8). For a rejected Form 1, read R15.9. Explain the separate rules on refunds and completed assessments in R12.
- Point borderline cases, high-value cases, entities, heirs and anyone with pending proceedings to a qualified tax professional, with the report in hand.

## 8. Worked skeleton

Placeholders only. It shows the path from facts to verdict.

```
Rules   snapshot dated [date]; sources: [official pages opened this run] [R-ids matched in downloaded copies, dates] [R-ids snapshot only] [R-ids changed]
Facts   confirmed on [date]
  T1  [AS1: asset type, country, first held in year, source of funds, evidence mark]
  T2  [AS1: held in periods ..; shown in the returns for: ..]
  T3  [income type from AS1, years ..; offered to tax: yes or no]
  T4  [AS1: scheme value basis, relief value by year]
Step A  something foreign: yes
Step B  gaps: [AS1, asset left out, years ..] [income left out, years ..]
        each gap year: [return furnished before commencement: yes or no] [open to revision: yes or no]
Step C  window [open, closing date from R1, days left] | person [R3, quote] | grounds [R4 ground, quote]
        exclusions [none on the answers in Block G] | limits [category total against the R6 or R7 limit, script output]
Step D  AS1 -> [category, R5 entry quoted] | income -> [category, R5 entry quoted, R17]
Step E  amount [script output, R6 and R7 figures] | dates [script output, R14 periods]
Step F  R18 by year [value under each reading against the threshold: side]
        R19 [year open until date; earlier years outside it] | R21 [silent] | R20 [quoted]
        routes table built
Step G  gaps no other route reaches: [list]  ->  [VERDICT LABEL]
        confidence [level, reasons] | what would change this [items]
```
