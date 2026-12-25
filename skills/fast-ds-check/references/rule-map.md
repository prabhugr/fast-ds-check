# Rule map

This file lists the rules the check needs and where each one is written in the official documents. It holds locations only. The values and the exact words are in the dated snapshot, which is `rules.md` and the group files in `rules/`, and `scripts/verify_rules.py` checks that snapshot against the fetched documents.

Use this map in three situations: a rule's quote was not found and you need to re-read the passage, a new official item may have changed a rule, or the case needs a rule that the snapshot lacks.

Section, rule and question numbers below are locators as they stood when this map was reviewed. If a number has moved, search the document for the topic.

Source ids are defined in `official-sources.md`.

## Contents

1. How to use this map
2. Scheme window and eligibility (R1 to R4)
3. Categories, amounts and limits (R5 to R7)
4. Valuation (R8, R9)
5. Exclusions, effect and finality (R10 to R13)
6. Process and Form 1 (R14 to R17)
7. Without a declaration (R18 to R21)
8. Special situations (R22 to R26)
9. The rules sheet
10. Consistency checks

## 1. How to use this map

For each rule you need to re-read:

1. Open the listed documents in the fetched folder and find the passage.
2. Copy the operative words exactly. Keep quotes short and precise.
3. Record the value, the quote, the source id, the locator (section, rule or question number, and page if useful) and how the document was obtained (live, archived with capture date, or supplied by the person).
4. Compare with the entry in the snapshot. Where the official words differ, apply the official words and give the rule the status "changed".
5. If two documents state the same rule, check they agree. If they do not, record both and flag it.
6. If the passage cannot be found, say so next to the rule. Keep memory out of it.

You do not need every rule for every case. The table of rule groups in `rules.md` says when each group is needed.

## 2. Scheme window and eligibility

**R1. When the scheme opens and closes.**
- S9: rule on short title and commencement; rule on definitions, where "last date" is defined.
- S8: the scheme chapter's commencement section, the definition of "last date", and the section on who may declare, which fixes the window.
- S6: questions on commencement, last date and the filing window. S3: the question on commencement and last date, and the table of forms and timelines.
- S1 and S2: any later notification or banner that changes the last date. S12 for press releases.
- Extract: commencement date, last date, and whether any document dated later than the rules changes it.

**R2. Valuation date.**
- S9 definitions. S6 question on the valuation date. S3 same.

**R3. Who can declare.**
- S8: definition of "assessee", including the residency conditions for a person who is now non-resident or not ordinarily resident.
- S6: the eligibility section. S3: the eligible-taxpayers question.
- S7: the section on residential status and eligibility, and the question on entities and legal heirs.
- S23: the portal's statement of the tests for residential status. The tests themselves sit in the Income-tax Act, outside the source list.
- Extract: the residency test and the year it is applied to.

**R4. Grounds for a declaration.**
- S8: the "Declaration by declarant" section. Note its wording about returns furnished before the scheme commenced.
- S6: the questions on grounds and on "any previous year". S3: the question on situations for declaration.

## 3. Categories, amounts and limits

**R5. The two categories.**
- S8: the table in the "Amount payable" section, column 2, and the definitions of "undisclosed asset located outside India" and "undisclosed foreign income".
- S6: the scope section. S3: the two-categories question. S7: the opening note that names the categories.
- Extract: the exact conditions for each category, in the Act's words.

**R6. Amount and limit for unexplained assets and untaxed foreign income.**
- S8 table, serial number 1, columns 3 and 4. S9: the rule on amount payable with its illustrations, and the rule on declaration limits.
- S6: threshold and amount questions with the worked example. S3 likewise.

**R7. Amount and limit for explained assets that were not reported.**
- S8 table, serial number 2. S9: amount-payable illustrations and the limits rule.
- S6 and S3: threshold, amount, and the over-the-limit question.
- S7: the questions on multiple assets and on multiple years, which say how many times the amount is paid.

## 4. Valuation

**R8. How each asset type is valued.**
- S9: the fair market value rule. It has a clause for each asset type (bullion and jewellery, artistic work, quoted shares, unquoted equity shares, other unquoted securities, immovable property, bank accounts, partnership interests, any other asset), a sub-rule for assets transferred before the valuation date, a sub-rule that prevents double counting when one asset funded another, and an Explanation that defines "quoted share".
- S6: the valuation section. S3: the valuation questions.
- S7: fractional shares, indexed cost, gifts and inheritance, assets acquired long ago.

**R9. Currency conversion.**
- S9: the two currency sub-rules. S6 and S3: the currency question.
- S7: the question that gives the conversion rate to apply and explains which day's rate is used.
- S26: the reference rate archive, for a currency or a date the FAQs do not cover. The person looks the rate up.

## 5. Exclusions, effect and finality

**R10. Where the scheme does not apply.**
- S8: the "Non-application" section. S6: the final section. S3: the "not available" question.
- S7: the questions on concluded assessments, concluded penalty proceedings, pending proceedings, and search or survey.

**R11. What a valid declaration gives.**
- S8: the sections on income or asset not being included in total income, on immunity, and on pending assessment proceedings.
- S6: the benefits section. S7: the scrutiny and confidentiality questions.
- Extract: what the immunity covers, under which Act, for which years, and that it is limited to what was declared.

**R12. Finality.**
- S8: the sections on non-refundability and on no rectification, revision or relief. S6 and S3: the matching questions.

**R13. When a declaration is invalid, and the valuation tolerance.**
- S8: the "Manner of making declaration" section, the sub-section on deemed invalidity.
- S9: the tolerance sub-rule. S6 and S7: the tolerance questions, including which assets it does not cover.

## 6. Process and Form 1

**R14. What happens after Form 1.**
- S8: the "Procedure relating to manner of payment" section. S9: the rules on Form 2, Form 3 and Form 4.
- S6: the processing section. S3: the forms-and-timelines table and the payment questions. S5 and S21 for the challan. S4 for the portal steps. S20 for Form 3.
- Extract: who issues the order and by when, the payment period, the extra period and its interest, the outer limit, the intimation, and the certificate.
- Use `scripts/due_dates.py` to turn these periods into calendar dates.

**R15. One form, refiling, and no additions later.**
- S7: the questions on multiple Form 1s, rejection, revising Form 1, and entering the same asset for several years.
- S3: the resubmission question. S6: the question on multiple assets in one form.

**R16. Partial declarations.**
- S7: the first questions under "Declarations". Extract what is covered and what is left exposed when only some items are declared.

**R17. Mixed and connected cases.**
- S7: an asset bought partly from untaxed money; an asset already declared in one category; filing under both categories; undisclosed income used to buy an asset.
- S3: the question on an asset bought from taxed income that later produced untaxed income.
- S9: the double-counting sub-rule and its second illustration.

## 7. Without a declaration

**R18. Small-value relief in the Black Money Act.**
- S10: the two penalty sections on failing to furnish a return and on failing to report foreign assets or income, each with its proviso and Explanation, and the footnotes that give the amending Act and commencement date.
- S11: the amending section, for the exact inserted words and the date.
- S8: any amendment to the prosecution sections.
- S19: the consolidated text of the Act, to see whether India Code has carried a recent amendment that the per-section records in S10 still lack.
- S7: the question on a small-value foreign account.
- S27: paragraph 3 explaining clause 156 describes the earlier bank-account exception to both reporting penalties. Use S11 for the substitution date. Read Q.67 in S7 in the context of the bank account it asks about. Apply the statutory asset coverage and identify any unresolved valuation issue.

**R19. Fixing the latest return instead.**
- S7: the worked example where a revised return is treated as sufficient compliance. Note the facts of that example and the assessment year and date it names.
- S8, S13 and S22: the time limit for revising a return for that assessment year, and which Act governs it.
- S29: the ITR-2 FAQ on the revised-return fee for the assessment year in the worked example.
- Extract: which assessment year can still be revised, until when, and what the FAQ says a revision achieves.

**R20. Consequences without a declaration.**
- S10: definition of "undisclosed asset located outside India"; charge of tax; penalty in relation to undisclosed foreign income and asset; the two reporting penalties; the prosecution sections.
- S7: the table comparing Black Money Act proceedings with a declaration.
- S24: how the Black Money Act values an asset when it taxes one.
- Extract the amounts and note the verb the statute uses for the officer's power.

**R21. Returns filed late or updated.**
- S10: the reporting-penalty section names the kinds of return it looks at. Read which sub-sections it lists.
- Do not assume an updated return cures a past omission. Say what the text covers and what it does not mention.

## 8. Special situations

**R22. Foreign tax credit.** S7: the question on credit for foreign tax under the scheme.

**R23. Joint holders and signing authority.** S7: the jointly-held accounts section.

**R24. Entities and legal heirs.** S7: the question on who else may declare.

**R25. Schedule FA basics.**
- S13: who must fill Schedule FA, the period it covers, its tables, and which return forms carry it.
- S16 and S17: the foreign-asset question and the schedules as printed in the return forms. S14: the simpler forms and who may use them.
- S10: the reporting-penalty sections state who is covered.
- S25: where a person can see the foreign asset information the department holds about them.
- S28: section 5(1) and (2) of the Income-tax Act, 1961, including the proviso for an individual who is resident but not ordinarily resident. Check income separately from Schedule FA.
- Extract the reporting period in the form's own words. The gap analysis depends on it.

**R26. Form 1 practicalities.**
- S4: prerequisites, parts, annexures, attachments, e-verification. S9: the notes printed on Form 1. S5: payment.

## 9. The rules sheet

The rules sheet for a run is the snapshot plus the status that the check gave each rule. Have it ready before applying anything to the person's facts, and show the rows you used in the report.

| Rule | Value | Exact words (short quote) | Source and locator | Status |
|---|---|---|---|---|
| R1.4 commencement | | | | official source opened this run / matched in downloaded copy (retrieval date) / archived copy (capture date) / supplied copy (origin) / snapshot only (date) / changed / not verified |
| R1.6 last date | | | | |
| News watch: later items on S1, S2, S12 | none found / details | | | |
| R2.1 valuation date | | | | |
| ... | | | | |

`scripts/verify_rules.py --only <ids> --table` prints these rows with the exact words, locator and status of each quote.

The verifier matches quotations against source copies. Record the source and retrieval date. Describe a check as live only when the official document was opened or fetched in this run. Read its conditions in context and validate the figures and units used in the case before drawing a finding.

## 10. Consistency checks

Before using the sheet, and whenever you re-read rules from the source:

1. The last date agrees across S9, S6, S3 and S1, or the difference is explained by a later notification.
2. The limits and amounts agree across S8, S9, S6 and S3.
3. The category names used in S7 map onto the table in S8.
4. Any archived document is recent enough. Compare its capture date with the dates of S2 items about the scheme.
5. Cross-references inside S8 that point to section numbers outside the chapter are read with the corrigenda in S18, which give the corrected numbers.
