# FAST-DS 2026 rules

Snapshot date: 2026-12-25

This is the index of the rules snapshot. The snapshot holds the rules of the Foreign Assets of Small Taxpayers - Disclosure Scheme, 2026, and of the provisions around it, as the official documents stood on the snapshot date. The rules themselves are in one file per rule group, in the folder `rules/` beside this file.

Each entry in those files gives a plain statement, its values, and the exact words of the official document with the source id and the place in it. `official-sources.md` lists the source ids.

Use the snapshot this way:

1. Open the files for the rule groups the case needs. The table below says when each group is needed, and `decision-flow.md` names the groups each step uses.
2. Check the entries against the official documents with `scripts/verify_rules.py`, or by opening the official address and finding the quoted words.
3. Apply the official words. Where they differ from an entry, the official words win and the entry counts as changed.

A Statement is a summary. The quoted words are the rule. A Note marks a place where two official documents differ or where the text is silent, and such points are left open on purpose.

## Rule groups

| Group | What it covers | File | When it is needed |
|---|---|---|---|
| R1 | When the scheme opens and closes | `rules/R01.md` | Every case |
| R2 | Valuation date | `rules/R02.md` | Every case with an asset |
| R3 | Who can declare | `rules/R03.md` | Every case with a gap |
| R4 | Grounds for a declaration | `rules/R04.md` | Every case with a gap |
| R5 | The two categories | `rules/R05.md` | Every case with a gap |
| R6 | Amount and limit for unexplained assets and untaxed foreign income | `rules/R06.md` | That category applies |
| R7 | Amount and limit for explained assets that were not reported | `rules/R07.md` | That category applies |
| R8 | How each asset type is valued | `rules/R08.md` | An asset has to be valued. Read the entries for its type |
| R9 | Currency conversion | `rules/R09.md` | A value is in a foreign currency |
| R10 | Where the scheme does not apply | `rules/R10.md` | Every case with a gap |
| R11 | What a valid declaration gives | `rules/R11.md` | A declaration is being considered |
| R12 | Finality | `rules/R12.md` | A declaration is being considered |
| R13 | When a declaration is invalid, and the valuation tolerance | `rules/R13.md` | A declaration is being considered, or a value is uncertain |
| R14 | What happens after Form 1 | `rules/R14.md` | Cost and dates are being worked out |
| R15 | One form, refiling, and no additions later | `rules/R15.md` | A declaration is being considered |
| R16 | Partial declarations | `rules/R16.md` | Some items may be left out of a declaration |
| R17 | Mixed and connected cases | `rules/R17.md` | Mixed sources of funds, both categories, or income from an asset |
| R18 | Small-value relief in the Black Money Act | `rules/R18.md` | Every case with a gap |
| R19 | Fixing the latest return instead | `rules/R19.md` | The latest return has a gap |
| R20 | Consequences without a declaration | `rules/R20.md` | Every case with a gap |
| R21 | Returns filed late or updated | `rules/R21.md` | A late or updated return is involved |
| R22 | Foreign tax credit | `rules/R22.md` | Foreign tax was paid on the income |
| R23 | Joint holders and signing authority | `rules/R23.md` | A joint holding, or authority to sign on an account |
| R24 | Entities and legal heirs | `rules/R24.md` | The declarant is an entity, or acts for someone who has died |
| R25 | Schedule FA basics | `rules/R25.md` | Every case, for the gap analysis |
| R26 | Form 1 practicalities | `rules/R26.md` | The person chooses to declare |

## Core entries

Most cases turn on the entries named here. Read the core entries of the groups the case needs first, and open the others as the facts call for them. The list at the end of this file marks them "(core)".

- Core: R1.4, R1.6, R1.7, R1.8, R1.9
- Core: R2.1
- Core: R3.1, R3.2, R3.3, R3.4, R3.6, R3.7, R3.10
- Core: R4.1, R4.3, R4.4, R4.5
- Core: R5.3, R5.5, R5.6, R5.7, R5.8, R5.9
- Core: R6.1, R6.2, R6.3, R6.4, R6.7, R6.8, R6.10
- Core: R7.1, R7.2, R7.4, R7.5, R7.6, R7.7, R7.9
- Core: R8.1, R8.6, R8.20, R8.29, R8.30, R8.32
- Core: R9.1, R9.2, R9.3, R9.4, R9.6, R9.10
- Core: R10.1, R10.2, R10.4, R10.6, R10.9
- Core: R11.1, R11.4, R11.5, R11.6, R11.7
- Core: R12.1, R12.3
- Core: R13.3, R13.4, R13.7, R13.8, R13.15
- Core: R14.2, R14.5, R14.6, R14.9, R14.10, R14.11, R14.13, R14.18, R14.19, R14.20, R14.21, R14.26
- Core: R15.1, R15.6, R15.8
- Core: R16.4, R16.5
- Core: R17.1, R17.3, R17.6, R17.11
- Core: R18.1, R18.2, R18.3, R18.4, R18.5, R18.6, R18.8, R18.9, R18.11, R18.13, R18.14, R18.17
- Core: R19.1, R19.6, R19.7, R19.8, R19.20, R19.10, R19.11
- Core: R20.1, R20.2, R20.5, R20.13, R20.14, R20.15, R20.16, R20.17, R20.18, R20.20, R20.22, R20.32
- Core: R21.1, R21.9, R21.14
- Core: R22.1
- Core: R23.1, R23.8
- Core: R24.3, R24.7
- Core: R25.3, R25.4, R25.5, R25.12, R25.18, R25.19, R25.20, R25.33, R25.34, R25.38, R25.49, R25.53
- Core: R26.2, R26.11, R26.14, R26.25, R26.27, R26.34

## Entry format

Each group file starts with a heading that carries the group id and title. Each entry under it has an id made of the group id and a number, a Statement line, optional Value lines, one or more Quote lines that give the source id, the place in the document and the exact words, and optional Note lines. `scripts/verify_rules.py` reads this format, so keep it when you edit a file.

## Known official items

The check script lists every line on the official pages that mentions the scheme. A line that contains one of the texts below is marked KNOWN. Any other line is marked NEW and needs reading before you rely on a date, an amount or a limit.

- Known [S2]: "Notification No. 114/2026"
- Known [S1]: "Rollout of Foreign Assets of Small Taxpayers Disclosure Scheme (FADS), 2026 on the Income Tax Portal"
- Known [S1]: "The Income Tax Department has enabled the Foreign Assets of Small Taxpayers Disclosure Scheme, 2026 (FADS 2026) on the e-Filing Portal"
- Known [S1]: "the window closes on 31 December 2026"
- Known [S12]: "Declare Under FAST-DS 2026 by 31 December 2026"
- Known [S12]: "is creating awareness among taxpayers about the Foreign Assets of Small Taxpayers"
- Known [S12]: "came into effect on 16 August 2026, and the last date for filing declarations under the scheme has been fixed as 31 December 2026"

## All entries

Every entry by id and title, in rule group order. Open the group file to read an entry in full.

<!-- BEGIN ENTRY LIST: written by tools/build_rules_index.py. Edit the group files and rebuild. -->

### R1. When the scheme opens and closes (`rules/R01.md`)

- R1.1 The Act leaves the commencement date to a notification
- R1.2 The Scheme Rules were notified on 14 August 2026
- R1.3 The Scheme Rules come into force on 16 August 2026
- R1.4 The Scheme commences on 16 August 2026 according to the FAQs (core)
- R1.5 The Act defines the last date as a notified date
- R1.6 The last date is 31 December 2026 (core)
- R1.7 The filing window (core)
- R1.8 No declaration after the last date (core)
- R1.9 Portal home page banner on the closing date (core)
- R1.10 Other portal items about the Scheme do not change the last date
- R1.11 The supplementary FAQs use 31.12.2026 as a filing day
- R1.12 Orders of the Board, including by way of relaxation
- R1.13 Power to remove difficulties
- R1.14 The FAQs describe the Scheme as a one-time voluntary disclosure scheme
- R1.15 Corrigenda to the Finance Act, 2026, dated 22 April 2026

### R2. Valuation date (`rules/R02.md`)

- R2.1 The valuation date is 31 March 2026 (core)
- R2.2 FAQs: fair market value is computed as on the valuation date
- R2.3 The Act's Table uses 31 March 2026 for the undisclosed asset
- R2.4 The Act leaves valuation to the rules
- R2.5 No RBI reference rate was published on the valuation date

### R3. Who can declare (`rules/R03.md`)

- R3.1 Assessee, first limb: resident in India in the previous year (core)
- R3.2 Assessee, second limb: non-resident or not ordinarily resident, but resident in a named year (core)
- R3.3 Second limb, condition (A): resident in the year the income relates to (core)
- R3.4 Second limb, condition (B): resident in the year the asset was acquired (core)
- R3.5 Meaning of previous year
- R3.6 Portal FAQ: status is seen for the year of the income or the acquisition (core)
- R3.7 CBDT FAQ: a person who is now non-resident (core)
- R3.8 Residential status stated in Form 1
- R3.9 Example: now non-resident, resident when the account was opened
- R3.10 A non-resident period followed by becoming resident (core)
- R3.11 Assets acquired while RNOR and not declared after becoming ROR
- R3.12 Form 1 entries for the RNOR case
- R3.13 Entities other than individuals
- R3.14 Legal heirs
- R3.15 Any person in section 132, eligible assessee in section 134
- R3.16 Declarant and declaration as defined in the Act
- R3.17 The words Small Taxpayers in the Scheme's name
- R3.18 Portal help page on non-resident individuals: an overview that is not exhaustive
- R3.19 Portal help page: residential status is determined under section 6 of the Income-tax Act, 1961
- R3.20 Portal help page: Resident, first condition (182 days)
- R3.21 Portal help page: Resident, second condition (60 days and 365 days)
- R3.22 Portal help page: Non-Resident
- R3.23 Portal help page: 182 days in place of 60 days for a visiting Indian citizen or person of Indian origin
- R3.24 Portal help page: 120 days in place of 60 days where income exceeds ₹ 15 lakh, from AY 2021-22
- R3.25 Portal help page: section 6(1A), deemed Resident, from AY 2021-22
- R3.26 ITR-2 form for AY 2026-27: Resident but not Ordinarily Resident, non-resident in 9 out of 10 preceding years
- R3.27 ITR-2 form for AY 2026-27: Resident but not Ordinarily Resident, in India for 729 days or less in 7 preceding years
- R3.28 ITR-2 form for AY 2026-27: Resident but not Ordinarily Resident, visiting citizen or person of Indian origin
- R3.29 ITR-2 form for AY 2026-27: Resident but not Ordinarily Resident, citizen not liable to tax in any other country

### R4. Grounds for a declaration (`rules/R04.md`)

- R4.1 A declaration may be made for any previous year (core)
- R4.2 Any previous year in section 132, and the years named in the immunity section
- R4.3 Ground (a): no return furnished (core)
- R4.4 Ground (b): asset or income left out of a return furnished before the Scheme commenced (core)
- R4.5 Ground (c): asset or income that escaped assessment (core)

### R5. The two categories (`rules/R05.md`)

- R5.1 What can be declared is set by the Table in section 133
- R5.2 Section 132 points to the income or asset that can be declared
- R5.3 Names used in the CBDT FAQs for the two serial numbers (core)
- R5.4 Names used on the e-filing portal for the two serial numbers
- R5.5 Sl. No. 1, entry (a): undisclosed asset located outside India (core)
- R5.6 Sl. No. 1, entry (b): undisclosed foreign income (core)
- R5.7 Sl. No. 2, entry (a): asset acquired from foreign income of a non-resident period (core)
- R5.8 Sl. No. 2, entry (b): asset acquired from income offered to tax (core)
- R5.9 FAQ and portal summaries of Sl. No. 2 use different words from the Act (core)
- R5.10 The supplementary FAQs name the Schedule as Schedule FA
- R5.11 FAQ on assets acquired while resident but not ordinarily resident
- R5.12 FAQ example of a gifted asset
- R5.13 FAQ on a loan given to a non-resident
- R5.14 FAQ on a joint holder named on a foreign account

### R6. Amount and limit for unexplained assets and untaxed foreign income (`rules/R06.md`)

- R6.1 Tax on the value of the undisclosed asset (core)
- R6.2 Tax on the undisclosed foreign income (core)
- R6.3 A further amount equal to the tax (core)
- R6.4 The total under Sl. No. 1 and the 60 per cent figure (core)
- R6.5 Worked example in the Rules and the CBDT FAQs
- R6.6 Second worked example, under rule 7
- R6.7 The limit of one crore rupees (core)
- R6.8 How the one crore limit is measured (core)
- R6.9 Items from different years are added together
- R6.10 When the aggregate is above one crore rupees (core)
- R6.11 The Act on a declarant who violates a condition
- R6.12 Whose declaration the limit is tested on
- R6.13 FAQ example where another undisclosed item is left out
- R6.14 Several items in one declaration: amount worked out on the aggregate

### R7. Amount and limit for explained assets that were not reported (`rules/R07.md`)

- R7.1 The fee of one lakh rupees (core)
- R7.2 The limit of five crore rupees (core)
- R7.3 Entries (a) and (b) share one limit
- R7.4 The value is taken on the valuation date (core)
- R7.5 One fee covers several assets (core)
- R7.6 One fee covers several years (core)
- R7.7 One limit across several assets and years (core)
- R7.8 Rules' illustration: two assets that total more than five crore rupees
- R7.9 FAQ answer when the value is above five crore rupees (core)
- R7.10 Rule 5 illustration for assets of different years
- R7.11 Joint holders: the ceiling is tested on each declarant's own Form 1
- R7.12 The fee does not vary with the value of the asset
- R7.13 FAQ example where another asset is left out

### R8. How each asset type is valued (`rules/R08.md`)

- R8.1 Value of the asset means fair market value fixed by the rules (core)
- R8.2 General approach as the CBDT FAQ summarises it
- R8.3 Meaning of indexed cost of acquisition
- R8.4 Bullion, jewellery or precious stone
- R8.5 Artistic work
- R8.6 Quoted shares and securities (core)
- R8.7 Meaning of quoted share or security
- R8.8 Meaning of established securities market
- R8.9 Meaning of meaningful annual value of shares traded
- R8.10 Meaning of meaningful volume of trading on an on-going basis
- R8.11 Meaning of unquoted share and security
- R8.12 Unquoted equity shares: higher of cost and a formula value
- R8.13 Unquoted equity shares: term A
- R8.14 Unquoted equity shares: term B
- R8.15 Unquoted equity shares: term L
- R8.16 Unquoted equity shares: terms PE and PV
- R8.17 Unquoted equity shares: indexed cost where the formula valuation is not carried out
- R8.18 Unquoted shares and securities other than equity shares
- R8.19 Immovable property
- R8.20 Bank account: sum of all deposits since the account was opened (core)
- R8.21 Bank account already declared under Chapter VI of the Black Money Act
- R8.22 Bank account: re-deposited withdrawals are not counted
- R8.23 Bank account: first illustration in the rules
- R8.24 Bank account: second illustration in the rules
- R8.25 Interest in a partnership firm, association of persons or LLP
- R8.26 Partnership interest, step 1: net asset on the valuation date
- R8.27 Partnership interest, step 2: the capital portion
- R8.28 Partnership interest, step 3: the residue
- R8.29 Any other asset (core)
- R8.30 Asset transferred before the valuation date (core)
- R8.31 Asset transferred without consideration or for inadequate consideration
- R8.32 No double counting when one asset funded another (core)
- R8.33 Double counting: first illustration in the rules
- R8.34 Double counting: second illustration, income used to buy an asset
- R8.35 Fractional shares, as the Supplementary FAQs treat them
- R8.36 Indexed cost is not replaced by a later valuation, as the Supplementary FAQs put it
- R8.37 Gift or inheritance: the donor's cost, as the Supplementary FAQs put it
- R8.38 Assets acquired before 1 April 2001, as the Supplementary FAQs put it
- R8.39 Jointly held asset: how the value is split, as the Supplementary FAQs put it
- R8.40 Signing authority: value of the account, as the Supplementary FAQs put it
- R8.41 Cost of acquisition is not defined in the Scheme Rules
- R8.42 Index figures used in the illustrations of the Supplementary FAQs

### R9. Currency conversion (`rules/R09.md`)

- R9.1 Values are reported in Indian rupees (core)
- R9.2 Permitted currencies: the RBI reference rate (core)
- R9.3 The day whose rate applies: the valuation date (core)
- R9.4 The US dollar rate published in the Supplementary FAQs (core)
- R9.5 The FAQ rate and undisclosed foreign income
- R9.6 Other currencies: first into US dollars, then into rupees (core)
- R9.7 Where that Central Bank specifies no dollar rate
- R9.8 Value is worked out in foreign currency before conversion
- R9.9 Different rates under the Black Money Act and for Schedule FA
- R9.10 Reference rates in the RBI archive for the days around the valuation date (core)

### R10. Where the scheme does not apply (`rules/R10.md`)

- R10.1 Proceeds of crime with proceedings under the Prevention of Money-laundering Act (core)
- R10.2 Assessment year for which a Black Money Act assessment has been completed (core)
- R10.3 Completed Black Money Act assessment with an appeal pending
- R10.4 Black Money Act assessment proceedings started by notice and not yet concluded (core)
- R10.5 Point in time at which completion of the assessment is tested
- R10.6 Concluded penalty proceedings under the Black Money Act (core)
- R10.7 Penalty already levied under section 42 or 43 for an asset
- R10.8 Penalty proceedings started by notice and not yet concluded
- R10.9 Asset discovered during a search or survey (core)
- R10.10 Certification in Form 1 that section 140 is not attracted

### R11. What a valid declaration gives (`rules/R11.md`)

- R11.1 Declared income or investment is kept out of total income (core)
- R11.2 Payment condition for keeping declared items out of total income
- R11.3 If the amount is not paid within the time allowed
- R11.4 Who is granted immunity (core)
- R11.5 What the immunity covers and under which Act (core)
- R11.6 Years covered by the immunity (core)
- R11.7 Immunity is limited to what was declared (core)
- R11.8 Form 4 certifies validity for the purposes of the immunity section
- R11.9 Pending assessment: the Assessing Officer takes the declaration into account
- R11.10 Pending Black Money Act assessment: payment made before the assessment is completed
- R11.11 Pending Black Money Act assessment: order passed before payment is made
- R11.12 Pending Black Money Act assessment: copies given to the Assessing Officer
- R11.13 Scrutiny assessment
- R11.14 Confidentiality of declarations
- R11.15 Security policies for the Forms

### R12. Finality (`rules/R12.md`)

- R12.1 No rectification or revision of an assessment (core)
- R12.2 No set off or relief in an appeal, reference or other proceeding
- R12.3 Amount paid is not refundable (core)
- R12.4 The order certifying payment is conclusive
- R12.5 Form 4 records payment as full and final settlement
- R12.6 Payment under an incorrect minor head of the challan
- R12.7 Portal remark on evaluation before Form 1 is submitted
- R12.8 Portal manuals: no correction or refund for a payment made through challan ITNS 289
- R12.9 Form 3 manual: duplicate payments are described as non-refundable

### R13. When a declaration is invalid, and the valuation tolerance (`rules/R13.md`)

- R13.1 Declaration to be complete, in the prescribed form and verified
- R13.2 Electronic verification: what it checks
- R13.3 Deemed invalid: a false material particular (core)
- R13.4 Deemed invalid: breach of a condition of the Scheme (core)
- R13.5 Form 1 verification: misrepresentation or suppression of facts
- R13.6 Form 1 verification: certificate about section 140
- R13.7 Valuation tolerance of twenty per cent (core)
- R13.8 Tolerance does not cover bank accounts (core)
- R13.9 Tolerance: the Supplementary FAQs explain it by reference to a valuer's report
- R13.10 Tolerance and immovable property, as the Supplementary FAQs put it
- R13.11 Tolerance and indexed cost, as the Supplementary FAQs put it
- R13.12 FAQ example: variance within the tolerance
- R13.13 FAQ example: variance above the tolerance
- R13.14 Non-payment: what the Act says
- R13.15 Non-payment: Form 2 and the FAQs treat the declaration as void (core)
- R13.16 Immunity is tied to a valid declaration
- R13.17 Partial declaration stays valid for what was declared, as the Supplementary FAQs put it
- R13.18 Earlier Form 1 becomes invalid on refiling, as the Supplementary FAQs put it
- R13.19 Form 4 certifies the validity of the declaration
- R13.20 FAQ illustration: tolerance on a valuer's report, and indexed cost accepted

### R14. What happens after Form 1 (`rules/R14.md`)

- R14.1 Electronic verification comes before the order
- R14.2 The order is passed in Form 2 (core)
- R14.3 Which authority issues the order
- R14.4 The process is electronic
- R14.5 Time limit for the Form 2 order (core)
- R14.6 Payment period (core)
- R14.7 Rule 7 illustration of the payment period
- R14.8 Payment is made electronically
- R14.9 Further period for payment (core)
- R14.10 Interest rate for the further period (core)
- R14.11 Amount on which the interest is computed (core)
- R14.12 Rule 7 illustration of interest
- R14.13 Outer limit for payment (core)
- R14.14 Form 2 wording: the declaration is void if the amount is not paid
- R14.15 Illustration and FAQ wording: benefit of the Scheme not available
- R14.16 Act wording: exclusion from total income depends on payment in time
- R14.17 Payment in parts
- R14.18 Intimation of payment in Form 3 (core)
- R14.19 Time limit for the intimation (core)
- R14.20 Form 3 records the date of receipt of Form 2 (core)
- R14.21 Order certifying payment in Form 4 (core)
- R14.22 Time limit for the Form 4 order
- R14.23 The Form 4 order is conclusive
- R14.24 What Form 4 certifies
- R14.25 Forms 1 to 3 are annexed to Form 4
- R14.26 Challan ITNS 289 (core)
- R14.27 Who can pay with ITNS 289
- R14.28 Major heads on the challan
- R14.29 Minor heads on the challan
- R14.30 A payment under the wrong minor head
- R14.31 Assessment year on the challan
- R14.32 One challan for tax and fee
- R14.33 Where the challan is on the portal after login
- R14.34 Where the challan is on the portal before login
- R14.35 Details to keep ready for the payment
- R14.36 Law under which the challan payment is made
- R14.37 One amount for several items in a declaration
- R14.38 Apparent error in Form 2
- R14.39 A grievance does not extend the payment deadline
- R14.40 FAQ example of the dates
- R14.41 Pending Black Money Act assessment: copy to the Assessing Officer
- R14.42 Pending Black Money Act assessment: payment before the assessment is completed
- R14.43 Pending Black Money Act assessment: assessment order before payment
- R14.44 Form 3 cites the Form 2 order and carries a declaration
- R14.45 Form 2, Part B: the rows that carry the amount payable
- R14.46 Form 3 manual: Form 3 can be submitted only once for a PAN
- R14.47 Form 3 manual: Form 3 is filed after full and final payment
- R14.48 Form 3 manual: example of the date by which the amount is payable
- R14.49 Form 3 manual: further period and outer limit, with its example date
- R14.50 Form 3 manual: interest is payable on the amount remaining unpaid
- R14.51 Form 3 manual: challan amount for a payment made in the further period
- R14.52 Form 3 manual: a part of a month counts as a full month
- R14.53 Form 3 manual: worked example with a part payment before the initial due date
- R14.54 Form 3 manual: the same example if the whole balance is paid in November 2026
- R14.55 Form 3 manual: if the full amount and interest are not paid within the outer limit
- R14.56 Form 3 manual: the challans have to add up before the portal accepts Form 3
- R14.57 Form 3 manual: time for Form 3 in its table of forms
- R14.58 Form 3 manual: Form 2 and the payment come before Form 3
- R14.59 Form 3 manual: modes of e-verification
- R14.60 Form 3 manual: where Form 3 is on the e-Filing portal
- R14.61 Form 3 manual: the four parts of Form 3
- R14.62 Form 3 manual: Part A is pre-filled from the profile
- R14.63 Form 3 manual: Part B is calculated by the system
- R14.64 Form 3 manual: Row 3 of Part B lists each month after the initial due date
- R14.65 Form 3 manual: Part C lists each challan
- R14.66 Form 3 manual: a payment that is not yet shown in Part C
- R14.67 Form 3 manual: declaration, preview and submission
- R14.68 Form 3 manual: where the filed Form 3 and Form 4 are downloaded
- R14.69 Form 3 manual: Form 4 follows a Form 3 that is submitted and e-verified
- R14.70 Form 3 manual: the Outstanding Amount Mismatch error in Part B
- R14.71 Form 3 manual: interest is paid through the same challan
- R14.72 e-Pay Tax manual: what is needed to create the challan before login
- R14.73 e-Pay Tax manual: what is needed to create the challan after login
- R14.74 e-Pay Tax manual: payment gateway through authorised banks
- R14.75 e-Pay Tax manual: pop-up for an individual whose PAN is not linked with Aadhaar
- R14.76 e-Pay Tax manual: assessment year and minor head are filled in by the system
- R14.77 e-Pay Tax manual: fee for Sl. No. 2 cases cannot exceed ₹1,00,000 on the challan
- R14.78 e-Pay Tax manual: preview before the payment is made
- R14.79 e-Pay Tax manual: after a successful payment

### R15. One form, refiling, and no additions later (`rules/R15.md`)

- R15.1 One consolidated Form 1 (core)
- R15.2 Several assets or income items in the same Form 1
- R15.3 More than one type of asset or income in Part B
- R15.4 Both categories in a single Form 1
- R15.5 An asset held over several years is entered once
- R15.6 Refiling before Form 2 is issued (core)
- R15.7 A refiled Form 1 carries the current date
- R15.8 No further Form 1 once Form 2 is issued (core)
- R15.9 A rejected Form 1
- R15.10 A wrongly filed Form 1

### R16. Partial declarations (`rules/R16.md`)

- R16.1 Category A covers only income or assets not offered to tax
- R16.2 Category B covers only assets not declared in Schedule FA
- R16.3 Category A: some undisclosed income declared and other income found later
- R16.4 Category B: some assets declared and another asset found later (core)
- R16.5 What is left outside the immunity (core)
- R16.6 No further Form 1 for an omitted item once Form 2 is issued
- R16.7 Ceilings where only some items are declared
- R16.8 Wording on completeness in the Act and in Form 1

### R17. Mixed and connected cases (`rules/R17.md`)

- R17.1 Asset bought partly from taxed income and partly from undisclosed income (core)
- R17.2 Asset declared under Category A is not declared again under Category B
- R17.3 Both categories can be used in a single Form 1 (core)
- R17.4 The amount payable when both categories are used
- R17.5 One challan for tax and fee
- R17.6 Asset bought from taxed income that later produced untaxed income (core)
- R17.7 Rule 3(3): the old asset or bank account is reduced by the amount reinvested
- R17.8 Rule 3(3), Illustration 2: undisclosed income used to buy an asset
- R17.9 FAQ: no double taxation of the income and the asset bought with it
- R17.10 Form 1 user manual: assets bought from undisclosed foreign income
- R17.11 FAQ example: account funded from post-tax money that earned untaxed interest (core)

### R18. Small-value relief in the Black Money Act (`rules/R18.md`)

- R18.1 Section 42 proviso: small-value assets are outside the section (core)
- R18.2 Section 43 proviso: small-value assets are outside the section (core)
- R18.3 Kinds of asset the provisos cover and leave out (core)
- R18.4 The threshold and what it is measured on (core)
- R18.5 Date from which the substituted provisos have effect (core)
- R18.6 How rupee value is worked out for a foreign-currency account (Explanation to section 42) (core)
- R18.7 Section 43 uses the same method for rupee value
- R18.8 Section 49 (prosecution for not furnishing a return): small-value proviso added by the Finance Act, 2026 (core)
- R18.9 Section 50 (prosecution for leaving a foreign asset out of the return): small-value proviso added by the Finance Act, 2026 (core)
- R18.10 Date from which the section 49 and section 50 provisos are deemed inserted
- R18.11 How the supplementary FAQ words the relief from the reporting penalty (core)
- R18.12 How the supplementary FAQ words the relief from prosecution
- R18.13 FAQ: a small-value account whose deposits are from disclosed sources (core)
- R18.14 FAQ: a small-value account that holds undisclosed income or unaccounted deposits (core)
- R18.15 When the Finance Act, 2026 received assent
- R18.16 Consolidated India Code text: its date and the amending Acts it lists
- R18.17 Earlier reporting-penalty provisos for foreign bank accounts (core)

### R19. Fixing the latest return instead (`rules/R19.md`)

- R19.1 The FAQ's worked example: the account and the missed reporting (core)
- R19.2 The worked example: interest that was not disclosed
- R19.3 FAQ answer: an account funded from post-tax income
- R19.4 FAQ answer: interest earned while non-resident
- R19.5 FAQ answer: what remains liable if not declared
- R19.6 FAQ answer: a revised return treated as sufficient compliance (core)
- R19.7 The assessment year and the date the FAQ names (core)
- R19.8 The Act's time limit for a revised return: section 139(5) of the Income-tax Act, 1961 (core)
- R19.9 Date from which the substituted section 139(5) has effect
- R19.10 Fee on a revised return (section 234-I): when it applies (core)
- R19.11 Fee on a revised return (section 234-I): the amount (core)
- R19.12 Section 234-I: date from which it has effect
- R19.13 Returns for A.Y. 2026-27 and the Income-tax Act, 1961
- R19.14 The A.Y. 2026-27 return form has a row for the section 234-I fee
- R19.15 CBDT guide: a revised return as the way to add missed foreign assets and income
- R19.16 CBDT guide: the return form used for a revised return with Schedule FA
- R19.17 CBDT guide: the date it names for A.Y. 2025-26
- R19.18 Revised return under the Income-tax Act, 2025: section 263(5)
- R19.19 Fee on a revised return under the Income-tax Act, 2025: section 428(b)
- R19.20 Portal FAQ: revised and belated returns for AY 2025-26 and earlier years (core)

### R20. Consequences without a declaration (`rules/R20.md`)

- R20.1 Meaning of "undisclosed asset located outside India" (core)
- R20.2 What the Black Money Act taxes: the total undisclosed foreign income and asset (core)
- R20.3 Scope qualifier: variations made in an income-tax assessment (section 4(2))
- R20.4 Scope qualifier: income taxed under the Black Money Act stays out of income-tax total income (section 4(3))
- R20.5 Rate of tax under the Black Money Act (core)
- R20.6 The year in which an undisclosed foreign asset is taxed
- R20.7 The value that is taxed
- R20.8 Computation: no deduction, allowance or set-off (section 5(1)(i))
- R20.9 Computation: income already assessed to tax is taken off the asset's value (section 5(1)(ii))
- R20.10 Computation: the reduction in the case of immovable property (section 5(2))
- R20.11 Interest where foreign income was left out of the return or no return was furnished
- R20.12 Interest where advance tax was not paid on undisclosed foreign income
- R20.13 Penalty in relation to undisclosed foreign income and asset (section 41) (core)
- R20.14 Penalty for not furnishing a return (section 42): who is covered and when (core)
- R20.15 Penalty for not furnishing a return (section 42): the amount (core)
- R20.16 Penalty for not reporting a foreign asset or foreign income in the return (section 43): who is covered and when (core)
- R20.17 Penalty for not reporting a foreign asset or foreign income in the return (section 43): the amount (core)
- R20.18 The verb the statute uses for the officer's power to impose these penalties (core)
- R20.19 Before a penalty is imposed: notice and hearing
- R20.20 Prosecution for wilfully not furnishing a return (section 49) (core)
- R20.21 Section 49: no prosecution where the return is furnished before the assessment year ends
- R20.22 Prosecution for wilfully leaving a foreign asset or foreign income out of the return (section 50) (core)
- R20.23 Prosecution for wilful attempt to evade tax, penalty or interest (section 51(1))
- R20.24 Prosecution for wilful attempt to evade payment (section 51(2))
- R20.25 Presumption about state of mind in a prosecution (section 54)
- R20.26 Sanction needed before a prosecution (section 55(1))
- R20.27 Second and later offences (section 58)
- R20.28 What the CBDT guide says in general
- R20.29 FAQ comparison table: Category A in proceedings under the Black Money Act
- R20.30 FAQ comparison table: Category B in proceedings under the Black Money Act
- R20.31 FAQ figures for a declaration, for comparison
- R20.32 "Assessee" in the Black Money Act: the wording in S19 (core)
- R20.33 "Assessee" in S19: how the previous year of acquisition is fixed
- R20.34 "Assessee" in the Black Money Act: the wording in S10
- R20.35 Date the Black Money Act came into force: two wordings
- R20.36 Assets acquired before the Act began (section 72(c))
- R20.37 Assessment under the Act: the notice (section 10(1))
- R20.38 Assessment under the Act: the order (section 10(3))
- R20.39 Assessment where the notice is not complied with (section 10(4))
- R20.40 Time limit for completing an assessment (section 11(1))
- R20.41 Black Money Rules, 2015: the valuation rule is made for section 3(2)
- R20.42 Black Money Rules: bullion, jewellery or precious stone
- R20.43 Black Money Rules: artistic work
- R20.44 Black Money Rules: quoted shares and securities
- R20.45 Black Money Rules: quoted shares with no trading on the valuation date
- R20.46 Black Money Rules: meaning of quoted and unquoted share or security
- R20.47 Black Money Rules: unquoted equity shares
- R20.48 Black Money Rules: unquoted shares and securities other than equity shares
- R20.49 Black Money Rules: immovable property
- R20.50 Black Money Rules: bank account, the sum of all deposits since it was opened
- R20.51 Black Money Rules: bank account already declared under Chapter VI
- R20.52 Black Money Rules: bank account, re-deposited withdrawals are not counted
- R20.53 Black Money Rules: interest in a partnership firm, association of persons or limited liability partnership
- R20.54 Black Money Rules: any other asset
- R20.55 Black Money Rules: asset transferred before the valuation date
- R20.56 Black Money Rules: asset transferred without consideration or for inadequate consideration
- R20.57 Black Money Rules: no double counting when one asset funded another
- R20.58 Black Money Rules: converting a value in a permitted currency
- R20.59 Black Money Rules: converting a value in any other currency
- R20.60 Black Money Rules: the date of valuation and of conversion
- R20.61 Penalty notice: when it is issued (section 46(2))
- R20.62 Penalty order: approval needed above one lakh or five lakh rupees (section 46(4))
- R20.63 Penalty order: time limit (section 47(1))
- R20.64 Prosecution is independent of orders under the Act (section 48(2))
- R20.65 What a wilful attempt to evade includes (section 51(3))

### R21. Returns filed late or updated (`rules/R21.md`)

- R21.1 Section 43 names three kinds of return (core)
- R21.2 Section 50 names the same three kinds of return
- R21.3 Section 42 looks at whether the return was furnished before the end of the relevant assessment year
- R21.4 Section 49 looks at the return due under section 139(1) and the end of the assessment year
- R21.5 Foreign income not disclosed in a return: the returns that count (section 4(1)(a))
- R21.6 Foreign income where no return was furnished: the times that count (section 4(1)(b))
- R21.7 What the return form calls returns under sub-sections (1), (4) and (5)
- R21.8 Where the Income-tax Act, 1961 deals with an updated return
- R21.9 What the official guidance says about correcting an omission through a later return (core)
- R21.10 Portal news line on updated return utilities
- R21.11 Portal FAQ: a belated return for AY 2026-27
- R21.12 Portal FAQ: fee on a belated return (section 234F)
- R21.13 Portal FAQ: an updated return for AY 2026-27
- R21.14 Portal FAQ: an updated return for AY 2025-26 and earlier years (core)
- R21.15 Portal FAQ: updated returns under the Income-tax Act, 2025, described as the same in substance as section 139(8A)
- R21.16 Portal FAQ: time for an updated return under the Income-tax Act, 2025
- R21.17 Portal FAQ: an updated return whether or not an earlier return was furnished
- R21.18 Portal FAQ: what an updated return cannot result in
- R21.19 Portal FAQ: one updated return for a tax year
- R21.20 Portal FAQ: additional income-tax with an updated return
- R21.21 "Due date" for a return under section 139(1): fixed by a Table
- R21.22 Due date in the Table: any other assessee, 31st July
- R21.23 Due date in the Table: business or profession without audit, 31st August
- R21.24 Due date in the Table: companies and audit cases, 31st October
- R21.25 Due date in the Table: where section 92E applies, 30th November
- R21.26 Portal FAQ: the due date it gives for AY 2026-27
- R21.27 Portal news: due date for serial number 2 cases extended for AY 2026-27

### R22. Foreign tax credit (`rules/R22.md`)

- R22.1 FAQ: no DTAA or FTC benefit under the scheme (core)
- R22.2 Where the FAQ says DTAA or FTC benefit is allowable
- R22.3 Amount on undisclosed foreign income as worded in the Act

### R23. Joint holders and signing authority (`rules/R23.md`)

- R23.1 FAQ: each joint holder reports their own interest (core)
- R23.2 FAQ: a named joint holder is within the scheme's description, whoever funded the account
- R23.3 Worked example: spouse named on a jointly held account
- R23.4 Starting point for valuing a jointly held bank account
- R23.5 Split by share where each holder has a definite and ascertainable share
- R23.6 Equal split where there is no definite and ascertainable share
- R23.7 FAQ: limits are tested separately for each joint holder
- R23.8 Signing authority: the three conditions the FAQ lists (core)
- R23.9 FAQ: a signing authority who meets a condition declares in Schedule FA
- R23.10 How the return forms and the guide word signing authority
- R23.11 Signing authority: Category B where the asset was not declared in Schedule FA
- R23.12 Value of an account held as signing authority
- R23.13 Form 1 records the account holder name or names

### R24. Entities and legal heirs (`rules/R24.md`)

- R24.1 The Act's definitions use the word "person"
- R24.2 Words not defined in the scheme take their meaning from other Acts
- R24.3 FAQ: non-individual entities can file Form 1 (core)
- R24.4 Form 1 has a naming instruction for declarants other than individuals
- R24.5 Verification follows the mode required for the return
- R24.6 Payment challan heads for corporate and non-corporate PANs
- R24.7 FAQ: a legal heir can file Form 1 for a deceased person (core)

### R25. Schedule FA basics (`rules/R25.md`)

- R25.1 Schedule FA: title and purpose
- R25.2 The scheme's "relevant Schedule" and Schedule FA
- R25.3 The return form's question that leads to Schedule FA (core)
- R25.4 Who has to fill Schedule FA, as the guide puts it (core)
- R25.5 Who does not have to fill it: not ordinarily resident or non-resident (core)
- R25.6 Note in Schedule FA for non-citizens on business, employment or student visas
- R25.7 Meaning of "beneficial owner" in the guide
- R25.8 Meaning of "beneficiary" in the guide
- R25.9 Ownership column where the taxpayer is both legal and beneficial owner
- R25.10 Black Money Act section 43: who and what it covers
- R25.11 Black Money Act section 42: who and what it covers
- R25.12 Reporting period in the forms' own words (assessment year 2026-27) (core)
- R25.13 Reporting period as the guide states it
- R25.14 The guide's example for Assessment Year 2025-26
- R25.15 "Previous year" and "assessment year" in the Black Money Act
- R25.16 FAQ example: years in which a former resident was required to disclose
- R25.17 FAQ example: assets acquired while RNOR, after becoming ROR
- R25.18 Table A1: foreign depository accounts (core)
- R25.19 Table A2: foreign custodial accounts (core)
- R25.20 Table A3: foreign equity and debt interest (core)
- R25.21 Table A4: foreign cash value insurance or annuity contracts
- R25.22 Table B: financial interest in any entity
- R25.23 Table B: "financial interest", first case in the guide
- R25.24 Table B: "financial interest", second case in the guide
- R25.25 Table C: immovable property
- R25.26 Table D: any other capital asset
- R25.27 Table E: accounts with signing authority
- R25.28 Table F: trusts created outside India
- R25.29 Table G: any other income from a source outside India
- R25.30 Conversion into Indian currency for Schedule FA
- R25.31 Meaning of telegraphic transfer buying rate in the guide
- R25.32 Schedule AL alongside Schedule FA
- R25.33 Return forms that carry Schedule FA: ITR-2 and ITR-3 (core)
- R25.34 Guide: ITR-1 and ITR-4 do not have Schedule FA (core)
- R25.35 Guide: foreign assets or income and the use of ITR-1 or ITR-4
- R25.36 The ITR-1 and ITR-4 notification
- R25.37 Corrigenda listed on the portal
- R25.38 Form ITR-1: who it is for (core)
- R25.39 Form ITR-1: not for an individual with assets outside India
- R25.40 Form ITR-4: who it is for
- R25.41 Form ITR-4: not for an individual with assets outside India
- R25.42 Schedule FSI: income from outside India
- R25.43 Foreign income is also reported under its head of income
- R25.44 Schedule FSI: DTAA article where relief is claimed
- R25.45 Form 67 for foreign tax credit
- R25.46 Schedule TR: summary of tax relief
- R25.47 Provisions under which relief is claimed in Schedule TR
- R25.48 Guide: consequences of not reporting
- R25.49 Where a person can see the foreign asset information the department holds (core)
- R25.50 What the AIS shows of foreign assets and what it leaves out
- R25.51 CBDT note: messages sent to taxpayers about returns for AY 2026-27
- R25.52 CBDT note: the purpose it states for the display
- R25.53 Income chargeability is assessed separately from Schedule FA (core)

### R26. Form 1 practicalities (`rules/R26.md`)

- R26.1 Form 1 is made electronically to the income-tax authority
- R26.2 Where Form 1 is on the e-Filing portal (core)
- R26.3 Prerequisite: a PAN registered on the portal
- R26.4 Prerequisite: details and fair market value of what is declared
- R26.5 Prerequisite: supporting documents
- R26.6 Attachment format and size
- R26.7 Prerequisite: a mode of e-verification
- R26.8 Landing page of the form
- R26.9 The eight tabs of Form 1 on the portal
- R26.10 Part A: details of the declarant
- R26.11 Part B: type of asset or income (core)
- R26.12 Part B: residential status for the year of acquisition or earning
- R26.13 Assets acquired while Resident but Not Ordinarily Resident: clauses to fill
- R26.14 The annexure schedules A1 to A6 and I1 (core)
- R26.15 Adding records in an annexure
- R26.16 Bank account schedule (A1)
- R26.17 Valuer's estimate rows in schedules A2, A3 and A4
- R26.18 Shares and securities schedule (A5)
- R26.19 Income schedule (I1)
- R26.20 Part C: categorised summary of values
- R26.21 Part D: amount payable
- R26.22 Verification: the declarant's declaration
- R26.23 Verification: section 140 is not attracted
- R26.24 Verification tab on the portal
- R26.25 How the declaration is verified (core)
- R26.26 Preview and submission
- R26.27 Attachment: proof of acquisition or earning (core)
- R26.28 Attachment: valuation report
- R26.29 Form 1 Note 1: name in full
- R26.30 Form 1 Note 2: contents of the address
- R26.31 Form 1 Note 3: passport details
- R26.32 Form 1 Note 4: amounts in rupees
- R26.33 Form 1 Note 5: where valuation is not carried out
- R26.34 Payment comes after the Form 2 order (core)
- R26.35 Part B, item 3: consolidated statement of asset or income
- R26.36 The PAN used to file Form 1 is used for the payment and for Form 3

<!-- END ENTRY LIST -->
