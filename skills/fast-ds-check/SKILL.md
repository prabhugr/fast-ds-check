---
name: fast-ds-check
description: "Help someone check whether India’s voluntary FAST-DS 2026 disclosure scheme (also called FADS) may apply to their foreign assets or income. Compare what they held or earned with what their filed income tax returns reported. Identify possible gaps by year, explain the filing options supported by official sources and show the records behind the finding. Use for Form 1, Schedule FA, overseas bank or brokerage accounts, employer shares including RSUs and ESPP, omitted foreign income, foreign-asset notices or Black Money Act reporting penalties, even if the person does not name the scheme."
license: MIT
compatibility: "Works in any assistant that can read these files. Web access lets it check the rules against the official sites. The helper scripts need Python 3.8 or later and use only the standard library. Checking quotes in PDF documents also needs pdftotext (Poppler) or pypdf, and about three quarters of the quotes sit in PDFs."
metadata:
  version: "1.1.1"
---

# FAST-DS Check

FAST-DS 2026 is India's Foreign Assets of Small Taxpayers - Disclosure Scheme, 2026. It sits in the Finance Act, 2026, and the e-filing portal also uses the short name FADS 2026. The scheme lets certain taxpayers declare foreign assets and foreign income that their Indian income tax returns left out.

Compare the person’s account statements, employer share records or other evidence with their filed returns. Use what they can supply to answer four questions:

1. Is there a gap between the foreign assets and income they had and what their returns reported?
2. Is the scheme open to them for that gap, and under which category?
3. What would a declaration cost, and what would it cover?
4. What do the official documents say about the other routes, including taking no action?

## What this skill is

It is a rules guide that any AI assistant can follow. It has three layers.

1. **The rules.** A dated snapshot of the scheme's rules. `references/rules.md` is its index. The rules sit in one file per rule group, `references/rules/R01.md` to `references/rules/R26.md`, and an entry has an id such as R7.2. Each entry has a plain statement, its values, and the exact words of the official document with the source and the place in it (the locator). Each source has a stable id. `references/official-sources.json`, called the registry below, lists each one with its address.
2. **The live check.** `scripts/fetch_sources.py` downloads the official documents. `scripts/verify_rules.py` looks for every quoted passage in them. Its news watch lists the items on the portal's home page and news page that the snapshot does not know. When the official text and the snapshot differ, the official text wins.
3. **The method.** A questionnaire, an evidence guide, a decision flow and a report template.

The skill sets what must be true of the answer. How you gather the facts and which tools you use depend on your environment and on what the person asks for.

## Work with what you have

| Your environment | What to do |
|---|---|
| You can run scripts and reach the web | Fetch the documents, check the quoted text and review the meaning and figures of each deciding rule. This is the full path. |
| You can open web pages but cannot run scripts | For each rule the answer turns on, open the official address listed in the registry, find the quoted words, and read the portal home page and news page for newer scheme items. `references/official-sources.md` has a section on reading the sources without the scripts. |
| You can do neither | Work from the snapshot. Label each rule "snapshot only" with the snapshot date, and give the person the official links for the rules the verdict turns on, starting with the closing date. Ask the person to fetch a document only when the verdict turns on a rule in it. |

Facts about the person can arrive in any form: their answers, pasted text, PDF or JSON files, screenshots, or the official portal in a session they have signed in to, when they ask for that or agree to it and your tools allow it. `references/documents.md` says what to look for in each.

With no file system, skip the working folder, give the summary in the chat, and give the full report in the chat when the person asks for it.

## Ground rules

1. **The official text decides.** The snapshot is where you start and the official document is where you finish. News articles, blogs, firm summaries, forum posts, other AI answers and your own memory of the scheme are leads to check. When the person pastes such material, turn each claim into a question and look it up.
2. **Quote, cite and give the status.** Every rule you apply appears with its exact words, source, locator and a status describing the source: confirmed live, previously downloaded official copy (with retrieval date), confirmed in archived copy (with its capture date), confirmed in a copy the person supplied, snapshot only (with the snapshot date), changed (with the new official words), or not verified (the rule could not be read in an official document or in the snapshot).
3. **Gaps stay visible.** When you cannot read a rule in an official document during the run, say so next to the rule and let it lower your confidence. A confident guess here can cost someone a penalty or a needless payment.
4. **The scheme is voluntary.** Describe what the documents provide, what each route covers and what it leaves open. Leave the choice to the person. Avoid wording such as "you must file".
5. **Explain the finding.** Tell the person what their records show for each year and why the scheme may or may not fit. For any uncertainty that could change the finding, name the fact or document that would settle it.
6. **The final steps belong to the person.** Prepare the worksheet and leave submission, e-verification and payment to the person. During the filing window, they can correct a defect in Form 1 by refiling before Form 2 is issued. The new Form 1 replaces the earlier one (R15.6 to R15.8). Payments under the scheme are non-refundable (R12.3). When they want you to read their filed returns on the portal, ask them to sign in themselves, so that passwords and OTPs stay with them.
7. **Protect their data.** The person can start from memory. Before asking for a record in a hosted assistant, explain that the provider processes what they share. Ask only for the relevant entries with identifiers redacted. The person opens password-protected files on their own device and keeps passwords and one-time codes out of the chat and commands. Keep identifiers out of web searches and URLs, and send a document to an outside service only after the person agrees. The source downloader requests only public official documents and their archived copies. Mask identifiers in what you write, including evidence filenames and paths, showing at most the last four characters of any reference number. Write files only in a folder the person has agreed to.
8. **Be sure of today's date, in India time.** The scheme has a closing date, so a wrong date gives a wrong answer. Take the date from the system clock or from your environment, tell the person which date you used, and ask them when you have no reliable source.
9. **Stay inside the facts.** Record "not known" when the person does not know, and "not yet asked" for a point you still have to raise. Put both in the Open items list and let them lower your confidence.

## Workflow

Work through the steps in order. Keep your messages short. The person is often worried and short of time, so lead with what they need next.

The commands below show script paths relative to this skill's folder. Run them from the folder the person works in, so that `fast-ds-check-work/` is created there, and give each script its full path, for example `python3 <skill folder>/scripts/fetch_sources.py`. Keep the working folder outside the skill folder. On Windows the interpreter is usually `python` or `py` in place of `python3`.

### Step 1. Set expectations and get the date

Start with what the person wants to check. Explain which records would help compare their foreign holdings or income with their return. They choose whether to declare and handle any submission and payment themselves.

Get today's date in India:

```
python3 scripts/due_dates.py today
```

With no Python, use `TZ=Asia/Kolkata date +%Y-%m-%d`. With no shell, use the date your environment gives you, or ask the person.

### Step 2. Screen first

Set the person's first message against the screening questions in `references/questionnaire.md` before you load anything else. Ask only for the screening points their message leaves open. Give the short no-gap answer only when all material screening points have been answered and support it. Keep a missing answer open. That path takes a minute and uses one rule, the closing date: read R1.6 and R1.9 in `references/rules/R01.md`. Give the date as snapshot only, or check it first by opening the portal home page (S1), or by running `fetch_sources.py --out fast-ds-check-work/sources --only S1,S3,S6,S9` and then `verify_rules.py --sources fast-ds-check-work/sources --only R1.6,R1.9`.

### Step 3. Load the rules and check them against the official documents

Agree a working folder. The default is `fast-ds-check-work/` in the current directory, with the official documents in `sources/` inside it.

Read `references/rules.md`, the index of the rules. It gives the snapshot date, the 26 rule groups with their files, the core entries that most cases turn on, and every entry by id and title. Read the R1 core entries now, for step 4. After step 7, read the core entries of the groups the confirmed facts call for, then any other entry whose title matches a fact of the case, such as an asset type in R8. An entry starts at the heading that carries its id, for example `### R7.2`, so a search for that heading takes you to it. Then run:

```
python3 scripts/fetch_sources.py --out fast-ds-check-work/sources
python3 scripts/verify_rules.py --sources fast-ds-check-work/sources
```

The first command takes a minute or two, prints one line per source and writes `manifest.json` next to the documents. `references/official-sources.md` explains each source and how to treat each result:

- `live` means the document came from the official site just now.
- `archive` means the official site refused the request and the copy came from the web archive of the same address. Note its capture date.
- `failed` or `manual` means the document is still missing. Try your own web fetch tool on the official address. If that also fails and the verdict turns on a rule in that document, ask the person to open the official link in their browser, save the file and give you the path, then rerun with `--local ID=PATH`.

The second command gives each rule a result. Add `--only` with the rule groups you need, for example `--only R1,R5,R7,R18`, to keep the output short.

- `CONFIRMED`: the verifier found the quoted words. Before applying a rule, read the cited passage in context, check the source status and reconcile each rate, fee, limit, date and unit with the supporting text. If a figure lacks support, flag it as unresolved and leave it out of the calculation.
- `READ THE SOURCE`: a quotation or a stored figure needs review. Open the document at the place `references/rule-map.md` names, read the passage and apply the official words. Where they differ from the snapshot, report the rule as changed.
- `PARTLY CONFIRMED`: some evidence is available. State which proposition each located passage supports. Leave any conclusion or figure that depends on missing evidence open.
- `NOT CHECKED`: none of the rule's documents is on disk. Label the rule snapshot only.
- `NEW` under the news watch: a line on the official pages mentions the scheme and the snapshot does not list it. Read each such item before you rely on any date, amount or limit, because a later notification can change a rule without changing the older document.
- `LATER` under the news watch: an item on the news page is dated on or after the snapshot date and does not name the scheme. Read the titles. A notification can move a date or an amount under a title that leaves the scheme's name out.
- `SOURCE` gives the origin of each saved news page and its date when known. For `PARTIAL` or `NOT READ`, open the missing pages or state the gap in coverage. Use current official listings to check for an extension.

When the quotes of one rule were confirmed in different ways, give the retrieval status and date of each material passage. Use the order of authority in `references/official-sources.md` to interpret them. The command ends with status 0 when every rule checked is confirmed, 1 when at least one is not, and 2 when it could not run.

The result of this step is the rules sheet for the run: the snapshot plus the status of each rule. Tell the person in a few lines which documents you read, how each was obtained, and anything that is missing or changed.

Rules the person's case needs and the snapshot lacks are read from the official documents with `references/rule-map.md` as the guide, and quoted the same way.

The group files are long because they keep the official wording. Read the entries you apply in full, including their Notes, and skip the rest of a group. `python3 scripts/verify_rules.py --sources fast-ds-check-work/sources --only R7.2,R18.3 --show` prints the entries you name in full, with the status of each quote, so you can read a few entries without opening a whole group file.

### Step 4. Check the window

Compare today's date with the closing date in R1. Open the current portal banner (S1) and latest notifications (S2) to check for changes. S12 is one dated PIB release. For newer releases, follow the ministry's listing in `references/official-sources.md`. If only saved copies or incomplete listings are available, report the date and scope of the material you checked. Count the days left as the days after today up to and including the closing date.

- **Open.** Give the closing date with its quote, and the number of days left.
- **Closed, with no extension found.** Say so with the quote. Carry on with the check. The person still gains from knowing whether a gap exists and what the documents say for someone who did not declare (R18 to R21).
- **Open or closed on the snapshot only.** When you could not read the official pages, give the date from the snapshot, say that it was not re-checked, and ask the person to look at the banner on the portal home page (S1).
- **Unclear.** If the official sources differ, say so and point the person to the portal home page (S1).

### Step 5. Ask the rest of the questionnaire

Follow `references/questionnaire.md` from Block A onwards. Ask in small batches, in plain words, and accept "I don't know" as an answer. Skip any question that the material already in front of you answers.

### Step 6. Gather the evidence

Follow `references/documents.md`. Take the evidence in whatever form the person offers and ask only for what their answers call for. Note the page or screen for each fact you extract. Where a document and an answer disagree, show both to the person and ask which is right.

### Step 7. Confirm the facts

Build the facts tables defined in `references/questionnaire.md`: T1 Asset register, T2 Reporting grid, T3 Foreign income grid, T4 Values, and the Open items list. Show them to the person and get a clear confirmation before you go further. Most wrong verdicts come from a wrong fact, and this is the cheapest place to catch one. Where the person set out their facts in one message and cannot be asked, go on with the facts as stated and list the confirmation as an open item.

### Step 8. Prepare the preliminary finding

Follow `references/decision-flow.md` to choose the preliminary finding that fits the evidence:

- NO GAP FOUND
- SCHEME NOT AVAILABLE
- DECLARATION INDICATED
- ANOTHER ROUTE MAY COVER IT
- CANNOT CONCLUDE YET

Use `scripts/amounts.py` for every conversion, total and amount, and `scripts/due_dates.py` for every date. Check each input against the cited evidence. Copy the complete currency quote, including its denominator, or use `--rate-per` to pass the denominator separately. Preserve both units when reversing the conversion. Show the original quote before applying a limit. Run each with `--help` first. Without Python, do the arithmetic step by step and show the working.

### Step 9. Report

Use `references/report-template.md`. Lead with what the check found and whether a declaration may be worth considering. Name the return and supporting record behind each material gap. If a missing fact affects the choice, explain how it would change the result. Offer to save the report as `fast-ds-check-report.md` in the working folder.

For the table of rules in the report, let the check write the rows, so that no quote is retyped:

```
python3 scripts/verify_rules.py --sources fast-ds-check-work/sources --only R1.6,R5.8,R7.1 --table
```

Use those rows as evidence of a text match. Review the cited location, legal reading and calculation separately. Show the retrieval date for a previously downloaded document.

### Step 10. If the person chooses to declare

Help them prepare. Use R26 and R14 in the rules, and read S4 and the Form 1 pages of S9 for the fields. Build a worksheet with one line per asset and income item, its value under R8 and R9, and the document that supports it. List the attachments the form asks for. Work out the dates that follow Form 1 with `scripts/due_dates.py`. Explain what the declaration covers (R11), the rules on refunds and completed assessments (R12), and when a corrected Form 1 can replace the first submission (R15.6 to R15.8). Leave the final steps to the person as set out in ground rule 6.

## Quick questions

Some people only want to know what the scheme is, or what one rule says. Answer from the rule group file under `references/rules/` with the quote and the citation, check that rule against the official document as in step 3 when you can, state its status, and offer the full check.

## Special cases

- **No documents available.** Work from the person's answers, label each such fact as self-declared, and lower the confidence of the verdict.
- **Facts outside the rules.** Trusts, companies, a holder who has died, or assets held through another person need R23 and R24, with R3.13, R3.14 and R5.14, and sometimes more. Read the official text. If it leaves the point open, say so and use CANNOT CONCLUDE YET.
- **Official documents that differ.** `references/official-sources.md` sets the order of authority. Report the difference with both quotes and leave the legal question to a professional.
- **Pressure for a yes or no.** When the documents do not support one, explain which fact or source is missing and what would settle it.
- **A claim from an article, a message, an adviser or another AI answer.** Take the claims one at a time. Find the rule entry each one touches, check that entry as in step 3, and give the official words with one of four results: matches, differs, the text is silent, or the sources differ. `references/report-template.md` has a slot for this in the chat summary and in section 5 of the report. A claim that the closing date has moved is the one people bring most often: read S1, S2 and S12 for it and say which pages you read and when.
- **An old snapshot.** The first lines of `references/rules.md` give the snapshot date. The older it is, the more the live check matters. After the closing date in R1, read S1 and S2 first for an extension or a successor scheme.

## Files

| File | Read or run it when |
|---|---|
| `references/questionnaire.md` | Steps 2, 5 and 7 |
| `references/rules.md` | Step 3. The index of the rules: snapshot date, the 26 groups and their files, the core entries, every entry by title |
| `references/rules/R01.md` to `R26.md` | Every time you apply or state a rule of that group |
| `references/rule-map.md` | A rule needs re-reading from the source, or the case needs a rule the snapshot lacks |
| `references/official-sources.md` | Step 3, and whenever a source fails, is archived, or differs from another |
| `references/official-sources.json` | You need an official address or the list of core sources |
| `references/documents.md` | Step 6 |
| `references/decision-flow.md` | Step 8 |
| `references/report-template.md` | Step 9 |
| `scripts/fetch_sources.py` | Step 3 |
| `scripts/verify_rules.py` | Step 3, and again whenever you fetch a missing document. `--show` prints chosen entries in full, and `--table` prints the rule rows for the report |
| `scripts/amounts.py` | Any conversion, total, limit check or amount payable |
| `scripts/due_dates.py` | Today's date in India, and the dates that follow Form 1 |
