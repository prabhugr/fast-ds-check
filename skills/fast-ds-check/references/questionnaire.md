# Questionnaire

Use this file in steps 2, 5 and 7 of the workflow. It lists what to ask, why each answer matters, and the facts tables you build from the answers and the evidence.

The questions collect facts and hold no rule values. Where a question depends on a date, a period or a limit, take it from the rules sheet, for example "the valuation date recorded for R2".

## Contents

1. How to ask
2. Screening
3. Block A - Person and residency
4. Block B - Foreign assets
5. Block C - Foreign income
6. Block D - Returns filed
7. Block E - Source of funds
8. Block F - Values
9. Block G - Notices and proceedings
10. Closing check
11. Facts tables

## 1. How to ask

- Send three to five questions at a time. A long form makes people guess or give up.
- When time is short, ask first for what the verdict and the cost turn on: the residential status by year, the source of the money for each asset, the kind of asset (for a security, whether it is traded on an exchange), the total paid into a bank account since it was opened, and the form, kind and date of each return.
- Use plain words and put the tax term in brackets, for example "the year you came back to live in India (residential status)".
- Let the person answer in free text. Restate what you understood in a line or two and ask them to correct it.
- Give one line on why a question matters when the person may wonder, for example why you ask how an asset was paid for. Use plain words and leave the rule id out.
- Accept "I don't know". Record "not known", add it to the Open items list and move on. A guess entered as a fact does more harm than a visible gap.
- Take facts in whatever form the person offers: an answer, pasted text, a file, a screenshot, or the tax portal in a session they have signed in to. Note the form each fact came in, because `documents.md` ranks evidence by strength.
- Skip any question that a return, a statement, a screenshot or the portal has already answered. Returns and statements answer most of Blocks D and F, so ask early whether the person can share them.
- Stay neutral. Many gaps come from a preparer's choice of form or a missed schedule, and a person who feels accused stops volunteering facts.
- The check needs no PAN, Aadhaar or passport number, password, OTP or full account number, so leave those with the person. The last four characters of an account number are enough to tell accounts apart. When one of them appears in something the person shares, mask it in whatever you write.
- Run the check for one person at a time. A spouse, a joint holder, a family unit taxed on its own, or a company each needs a separate run, because R23 and R24 treat every holder separately.
- Cover years in which the person held foreign assets or had foreign income relevant to an Indian return. Include years without a Schedule FA obligation when an Indian receipt, accrual, business or profession could make the income chargeable (R25.53).

Question ids begin with Q so that nobody confuses them with table names in Schedule FA or in the Form 1 annexure.

Suggested order: Screening, Block A, Block B, a first request for returns and statements, Block D, Block C, Block E, Block F, Block G, Closing check. Ask Block G straight after the screening when the person mentions a notice, an order or any other proceeding, because R10 can settle the case before the other blocks matter. A person with one or two simple holdings can get through Block B in two messages.

## 2. Screening

Ask the five questions together. Include assets since sold, small or dormant holdings and assets kept after a return to India. Also ask about income in any year that could be taxable in India, including a year in which the person had no Schedule FA duty (R25.53).

| Id | Ask |
|---|---|
| QS1 | Did you at any time own or hold anything outside India: a bank account, a brokerage or investment account, shares or fund units (including shares from an employer's stock plan), property, an insurance or retirement plan, a stake in a company, firm or trust, a loan given to someone abroad, or anything else of value kept abroad? |
| QS2 | Was anything outside India held in another person's or an entity's name for your benefit, or paid for by you (beneficial owner, beneficiary)? |
| QS3 | Could you sign for or operate any account outside India, including an employer's, a company's or a family member's account (signing authority)? |
| QS4 | Did you earn or receive any income from outside India, even a small amount that stayed abroad: dividends, interest, sale proceeds, rent, salary, pension or fees? |
| QS5 | Has the tax department sent you any message, email or notice that mentions foreign assets or foreign income? |

These questions follow the foreign-asset question printed in the return (R25) and the classes of person named in the reporting sections of S10 (R20). If the fetched wording names a class these questions miss, ask about that class too.

**Reading the first message.** People often open with a general statement such as "nothing outside India". Set it against the five questions. Where it clearly answers a question, record the answer. Where it leaves a question open, mark that question "not yet asked" and ask it in your reply. Three things people forget belong to QS1: stock options that have vested, digital assets held with a platform abroad, and units in a fund that is not listed.

**Every answer is no.** Tell the person, in these words or close to them:

> NO GAP FOUND on your screening answers. You reported no foreign assets, beneficial interests, signing authority or foreign income relevant to an Indian return in the years reviewed. This finding rests on your answers. An additional account, holding or income item would reopen the check.

Add the closing date from R1.6 with its status, so that the person knows how long the window stays open if something turns up. That is the whole answer. Skip the evidence and confirmation steps, use the short form in `report-template.md`, and give no confidence level, because the result rests on the person's answers and on no rule.

**Some answers are still open.** Ask only for the unanswered screening points. Use CANNOT CONCLUDE YET if the person needs an interim brief. Issue NO GAP FOUND when the relevant screening answers are complete.

**QS1 to QS4 are no and QS5 is yes.** Ask what the message says, with any reference number masked. A message from the department sometimes refers to an item the person has forgotten.

- For a confirmed general reminder naming no specific asset or income, complete the other screening questions and record its scope. If the message cannot be found and its contents could change the result, use CANNOT CONCLUDE YET and ask for the notice or available details. R25.49 and R25.50 describe the AIS records and their limits. Suggest that the person reaches the portal by typing its address, because a link in a message can lead to a copy of the portal.
- When the message names an account, asset or income, record what the department reported and investigate the person's ownership, income and year. A message alone does not establish a reporting omission.
- The message is a notice under a stated provision. Record it under QG1 and QG2 and carry on with Block A.

**Any answer is yes or "not sure".** Carry on with Block A.

**An asset held in India that invests abroad.** Go by where the asset itself is held. When the person is unsure whether something is held outside India, record what the institution's statement says about where the account or the units are held, and add an open item.

## 3. Block A - Person and residency

| Id | Ask | Why | Record |
|---|---|---|---|
| QA1 | Who is this check for: you as an individual, a Hindu undivided family, a company, firm, LLP, trust or other body, or someone who has died and whose affairs you handle? | R3 defines the eligible person. R24 says who else may declare and in what capacity. | Type of person, and the capacity of whoever is answering. |
| QA2 | In which years did you live in India, and in which years abroad? If you moved, on what dates? | R3 applies a residency test to particular years. R20 and R25 place the reporting duty on a person with a particular status. | For each financial year: where the person lived, with arrival and departure dates. |
| QA3 | What residential status did your return show for each year: resident and ordinarily resident, resident but not ordinarily resident, or non-resident? | The same rules. The return is the best evidence of the status claimed. | Status per year, marked "from return" or "self-declared". |
| QA4 | What was your residential status in the latest year, and in each year in which you acquired a foreign asset or earned foreign income? | R3 defines the eligible person by status in "the previous year" and names no year (R3.1 Note). The portal FAQ looks at the year of the income or the acquisition (R3.6). | Status for the latest previous year and for each year of acquisition or income. |
| QA5 | Were you non-resident, or resident but not ordinarily resident, in any year in which you acquired a foreign asset or earned foreign income? | R5 has its own entry for assets bought from income earned abroad by a non-resident. Form 1 asks for the status in the year of acquisition or earning, and for passport details in some cases (R26). | Status beside each asset and income item. The person enters any passport details on the portal, so leave them uncollected. |
| QA6 | Are you a citizen of India? If you are a citizen of another country, were you in India on a business, employment or student visa? | The return form carries a note for that case on assets acquired while non-resident (R25.6). | Citizenship, and the kind of visa by year. |

Take the status from the filed return and clarify whether “resident” means ordinarily resident or not ordinarily resident. Use R3.18 to R3.29 for the published guidance and R25.53 for income chargeability. Where no return exists or the claimed status is in doubt, record the travel dates and which year’s status still needs confirmation.

## 4. Block B - Foreign assets

Build the list first, then ask the detail for each item. Give every asset an id in T1: AS1, AS2 and so on.

| Id | Ask | Why | Record |
|---|---|---|---|
| QB1 | What is it? | R8 values each asset type by its own method, and the Form 1 annexure has a part for each type (R26). | The R8 type, in the words of the fetched rule: account with a bank; quoted shares and securities; unquoted equity shares; other unquoted shares and securities; immovable property; bullion, jewellery or precious stones; artistic work; interest in a firm, association or LLP; any other asset. When unsure, record the institution's own description and add an open item. |
| QB2 | Which country is it in, which institution holds it, and in which currency? | Form 1 asks for the location and holder details (R26). R9 converts by currency. | Country, institution, currency, and the last four characters of the account or plan reference. |
| QB3 | When did you get it? Do you still have it? If it was sold, closed or given away, when, to whom and for how much? | R8 has a separate method for an asset transferred before the valuation date. T2 needs the years it was held. | Each acquisition date; date and manner of disposal; sale price, or the value on that date if nothing was paid. |
| QB4 | Whose name is it in? Is anyone else a holder, and in what shares? | R23 treats each holder separately and splits the value by share. | Holders by role (self, spouse, parent and so on), and each share or "no fixed share". |
| QB5 | If it is in another name: did you pay for it, or do you benefit from it? | R5 covers assets held as beneficial owner. R20 and R25 also reach beneficiaries. | Legal owner, beneficial owner or beneficiary, and who provided the money. |
| QB6 | For an account you can only sign for: whose account is it, in what capacity do you sign, and do you have any personal interest in the money? | R23 covers signing authority and says when it carries a reporting duty. | Capacity (director, employee, family member), and personal interest yes or no. |
| QB7 | How did it come to you: bought, received under an employer's plan, gifted, inherited, or left from a time you lived abroad? | R5 sorts assets by where they came from. R8 has a cost rule for gifts and inheritance. | Mode of acquisition. For an employer's plan: grant date, each vesting or purchase date, units received, and units sold or withheld for tax. For a gift or inheritance: the giver by role, the date, and the giver's cost and year of purchase if known. |
| QB8 | For shares, funds and bonds: which issuer, what kind of security, how many units (fractions count), and is it traded on a stock exchange? Which one? | R8 separates quoted from unquoted securities and defines "quoted". Form 1 asks for these details (R26). | Issuer, type, quantity by acquisition date, exchange and its country. |
| QB9 | For a bank account: when was it opened, and can you get statements from opening up to the valuation date? | R8 values a bank account from the deposits and withdrawals over its life. A closing balance alone cannot give that figure. | Opening date, and whether full statements exist. |
| QB10 | Did money from selling one foreign asset, or from a foreign bank account, pay for another foreign asset? | R8 and R17 stop the same money being counted twice. | The link between asset ids, with amount and date. |

Prompts for "any other asset", since people forget these: an insurance or annuity contract with a cash value; a retirement or pension account; a loan or deposit given to a person or entity abroad; units in an unlisted fund; an interest in a trust; vested stock options; digital assets held with a platform abroad; valuables kept abroad. Record each one even when you doubt that it counts. Whether it is an asset located outside India is a question for R5 and R8, and for the Open items list when the official text leaves it unsettled.

## 5. Block C - Foreign income

| Id | Ask | Why | Record |
|---|---|---|---|
| QC1 | What income came from outside India in each year: dividends, interest, gains on a sale, rent, salary or fees for work abroad, pension, anything else? | R5 defines undisclosed foreign income, and Form 1 lists income apart from assets (R26). | One T3 row per type, year, country and source asset, with the amount in the foreign currency. |
| QC2 | Where did the income first reach you and where did it arise? What was your residential status that year? If you were resident but not ordinarily resident, did the income come from a business controlled in India or a profession set up in India? | R25.53 governs the scope of total income. R3 and R5 separately govern scheme eligibility. | Year, status, place of receipt and accrual, evidence for any India connection and any unresolved tax question. |
| QC3 | Was it included in your Indian return for that year? In which schedule, and for what amount? | R5 turns on whether the income was offered to tax. | Yes, no or part, with the schedule and the amount shown. |
| QC4 | Was foreign tax taken from it, and did you claim credit for that tax in India? | R22 says how the scheme treats foreign tax credit. | Foreign tax per item, and whether credit was claimed in the return. |
| QC5 | Was the income credited as cash, used to buy more units, or transferred elsewhere? | R17.1 and R17.11 distinguish the original funding from later interest and new purchases. | Destination, amount, purchase dates, newly acquired units and the asset id where applicable. |

Ask about small amounts too. Read the fetched text of R5 for any lower limit before you set an item aside.

## 6. Block D - Returns filed

Ask for every year in range. The filed returns answer most of this block, whether the person hands over the files or shows them on the portal. Read them first and confirm with the person.

| Id | Ask | Why | Record |
|---|---|---|---|
| QD1 | Did you file an income tax return for the year? If you haven't filed, has the department completed an assessment for that year? | R4 covers a failure to file. R21.11 and R21.12 give the time limit and fee for a belated return for the latest year in the snapshot. | Whether a return was filed, the assessment status and any completion date for each year. |
| QD2 | Which return form did you use, and on what date did you file it? | R25 says which forms carry the foreign-asset schedule. R4 compares the filing date with the scheme's commencement date (R1). | Form name, filing date, and whether that form carries the foreign-asset schedule. |
| QD3 | Was it filed on time, filed late, revised, or filed as an updated return? | R21: the reporting rules name the kinds of return they look at. R19 concerns revised returns. | The kind of each filing for the year, with the provision printed on the return or acknowledgement. |
| QD4 | How did the return answer the foreign-asset question, and what period did that question specify? | R25.3 and R25.12 separate the question period from the period printed in each Schedule FA table. | The answer, location and period as printed. |
| QD5 | What did the foreign-asset schedule show: which assets, in which table, with which figures? | R4, R5 and R25. The gap is the difference between what was held and what this schedule showed. | For each asset and year, one of: shown and matches; shown with differences (list them); not shown; no schedule in that form; no return filed. |
| QD6 | Was the foreign income for the year in the return, and was credit claimed for foreign tax? | R5 and R22. | Entries for T3. |
| QD7 | Has any return been revised to add missing items? Can the latest return still be revised? | R19 describes a route through a revised return for a year that is still open. | Revisions made, with dates, and the date and kind of the latest return. |

## 7. Block E - Source of funds

Ask for each asset in T1. Tell the person why in plain words: the scheme sorts assets by where the money came from, and the amount payable follows from that.

| Id | Ask | Why | Record |
|---|---|---|---|
| QE1 | Where did the money for this asset come from? | R5: the entry in the table depends on the source. | One or more of: income taxed in India; income earned abroad while non-resident; gift; inheritance; loan; proceeds of another asset; other; not known. Give amounts where the sources are mixed. |
| QE2 | For shares from an employer's plan: was their value taxed as salary in India when you received them? | R5 has an entry for assets acquired from income offered to tax. | Yes, no or part, by year, and the salary certificate that shows it. |
| QE3 | For assets bought with money sent from India: from which Indian account, on what dates, and was that money saved from income shown in your returns? | The same entry in R5. | Remittance dates and rupee amounts, the bank's record, and the returns that show the income. |
| QE4 | For assets bought from income earned abroad: in which years did you earn it, and what was your status then? | R5 has an entry for income earned abroad by a non-resident. | Years, status, and evidence of the earnings. |
| QE5 | For a gift or inheritance: who gave it, and how did they pay for it? | R8 looks to the giver's cost, and S7 looks at the giver's source. | The giver by role, the giver's source if known, and the evidence. |
| QE6 | Is there any part of the money that you cannot explain or cannot show papers for? | R5 defines an undisclosed asset by the lack of a satisfactory explanation of its source. R17 covers assets with mixed sources. | The unexplained amount and the reason. |
| QE7 | Did any foreign income that was left out of your returns go into this asset? | R17. | Amount and years, linked to T3. |

## 8. Block F - Values

Ask for every value in the foreign currency, with its date. Leave conversions and totals to `scripts/amounts.py`, at the rate the rules sheet records for the rule being applied (R9 or R18).

| Id | Ask | Why | Record |
|---|---|---|---|
| QF1 | What did the asset cost, and when was each payment made? | R8 uses cost in every method. | Cost of each lot, with currency and date. For shares from an employer's plan, record both any price paid and the value taxed on receipt. |
| QF2 | What was it worth on the valuation date? | R2 fixes the date. R8 names the measure for each asset type. | The inputs R8 names for that type. Examples: for quoted securities, the quantity held and the price range the rule uses; for a bank account, every deposit and withdrawal since opening; for property, jewellery, art and unquoted holdings, a valuer's report if one exists, or the cost and year of purchase for the fallback the rule gives. |
| QF3 | Which statements show the balances of all relevant accounts on the same dates and the values of other holdings during the year? | R18 and R18.17 use different asset coverage and thresholds depending on when the default arose. | Balances by date for combined accounts, acquisition cost, dates and values underlying the applicable test, and gaps in statement coverage. |
| QF4 | Which period does each figure cover? | R25 sets the reporting period for Schedule FA. R18 speaks of a year. The two periods can differ. | The period beside every figure. |
| QF5 | If the asset is held jointly, what is your share? | R23 splits the value among holders. | Share, or "no fixed share". |
| QF6 | Has a valuer already valued it? Who recognises that valuer? | R8 says whose valuation counts. R13 gives a tolerance in some cases only. | Report date, value, and the valuer's recognition. |

Record dated values so that totals across assets can be taken on the same date. Adding each asset's own highest value gives an upper bound only.

## 9. Block G - Notices and proceedings

| Id | Ask | Why | Record |
|---|---|---|---|
| QG1 | Have you had any notice, email, text or portal message from the tax department about foreign assets or foreign income? | R10 and R11. S13 explains how the department learns of foreign accounts. | Date, the provision quoted, the year, and what it asks for. |
| QG2 | Is any assessment or reassessment open for these years, under the Income-tax Act or the Black Money Act? Has one been completed under the Black Money Act? | R10 shuts out some completed proceedings. R11 says how a pending one is handled. R4 has a ground for income or assets that escaped assessment. | Year, Act, stage and dates. For a notice or an order: the assessment year it names, its date, which asset or income it covers, and whether an appeal has been filed. |
| QG3 | Has a penalty under the Black Money Act been proposed or levied for any of these assets? | R10, with the S7 answers on penalty proceedings. | Asset id, year and stage. |
| QG4 | Has there been a search or survey at your home or workplace? | S7 deals with this under R10. | Date, and whether these assets came up. |
| QG5 | Is any proceeding under the money-laundering law connected with these assets or this income? | R10. | Yes or no, and the stage. |
| QG6 | Did you declare any of these assets under an earlier disclosure window? | R8 computes a bank account differently after such a declaration. | Year, asset and amount declared. |
| QG7 | Have you already filed Form 1 under this scheme? Has an order in Form 2 arrived? | R15 allows one form and limits refiling. The dates in R14 run from these events. | Dates of Form 1 and Form 2, if any. |
| QG8 | Does anything else on the exclusion list apply to you? | R10. Read the fetched list to the person in plain words. | Yes or no for each item on the list. |

## 10. Closing check

Before you build the tables, ask once more: "Is there any other account, holding or income outside India, however small or old, in your name or held for you?" The reason is in R15 and R16. A declaration reaches only what it lists, and the chance to add to it is limited.

## 11. Facts tables

Build these in step 7 and show them to the person for confirmation. Rules for every table:

- Each cell carries its evidence: the record and the place in it (file and page, screenshot, or portal page with the date read), or "self-declared". Give every table an Evidence column for this.
- Write "not known" where a fact is missing, and add it to the Open items list.
- Mask identifiers. Show the last four characters at most, and name people by role.
- Keep amounts in the currency of the record, with the date. Conversions come later, from `scripts/amounts.py`.
- Label each year by its financial year and its assessment year, as printed on the return.

| Table | One row per | Columns |
|---|---|---|
| **T1 Asset register** | Asset | Asset id (AS1, AS2 and so on). Type, in the words of R8 (QB1). Description: issuer or nature, institution, country, masked reference. Currency. Acquired: dates and mode (QB3, QB7). Disposed: date, manner and proceeds, or "still held". Holders by role with shares, and the person's own role (QB4 to QB6). Source of funds with amounts (Block E). Links: asset ids that funded it or were funded by it, and income reinvested in it. |
| **T2 Reporting grid** | Asset and year | Year. Asset id. Held in the reporting period recorded for R25: yes, no or part. Residential status for the year. Return: form, kind, filing date, or "none". Whether that form carried the foreign-asset schedule. Answer to the foreign-asset question, as printed. What the return showed, as one of: shown and matches; shown with differences; not shown; no schedule in that form; no return filed. Differences: table used, values and dates shown, set against the records. |
| **T3 Foreign income grid** | Income item and year | Year, type, country and source asset. Amount, currency and date. Residential status, place of receipt and accrual, India connection and chargeability under R25.53 or the question that still needs to be settled. Amount included in the return and its schedule. Foreign tax and any credit. Record cash interest separately from new purchases funded by income. |
| **T4 Values, part 1** | Asset | For the valuation under R8. Asset id and type. Cost of each lot, with date and currency. Valuation-date inputs: the figures R8 names for this type, each with its date. Transfer details for an asset disposed of before the valuation date: date, price, or value on that date. Reductions: amounts moved into another asset (R8, R17), with the linked asset id. The person's share of a joint holding. |
| **T4 Values, part 2** | Asset and period | For R18, and for comparison with the return. Asset id and type. Period, and the rule that defines it. Highest value, with date. Closing value, with date. Cost to the end of the period. |
| **Open items** | Missing or doubtful fact | What is missing or in doubt. The table cell and the rule it affects. The record or the person that would settle it. Status: open, or resolved with the date. |

In T2 the return details repeat on each row for a year. You may keep them in a short header for the year instead.
