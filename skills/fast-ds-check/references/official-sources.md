# Official sources

This file lists the official documents behind the rules snapshot (`rules.md` and the group files in `rules/`), and says how to fetch them and how to treat each result. The snapshot is a dated copy of words from those documents. Check it against the documents themselves on every run, because dates, limits and FAQs can change, and a later notification can replace an earlier one.

The machine-readable copy of this list is `official-sources.json`. `scripts/fetch_sources.py` reads that file. Keep the two in step.

## Contents

1. How to load the sources
2. The sources
3. Which source wins when two disagree
4. What to do when a source cannot be fetched
5. What does not count as a source

## 1. How to load the sources

Run the fetch script from the folder the person works in, with the script's full path, and give it a working folder there. Then run the check:

```
python3 scripts/fetch_sources.py --out fast-ds-check-work/sources
python3 scripts/verify_rules.py --sources fast-ds-check-work/sources
```

The first script downloads each document, writes a text version beside it, and writes `manifest.json`. The second looks for every quote of the snapshot in those text files and lists the items on the official news pages that the snapshot does not know. The manifest records, for every source, the official URL, where the bytes actually came from, the time, a SHA-256 hash and one of these modes:

| Mode | Meaning | How to describe it in the report |
|---|---|---|
| `live` | Fetched from the official URL just now | "official site, read on <date>" |
| `archive` | The official site refused or failed, so an archived copy of the same URL was used | "archived copy of the official URL, captured <date>" and warn that the live document may be newer |
| `local` | The person downloaded the file and supplied it | "supplied by you, downloaded from <where> on <when>" |
| `failed` / `manual` | Not on disk | Label every rule that rests on it "snapshot only", with the snapshot date |

With no shell, open each official address with your own web tool and look for the quoted words there. With no web access either, work from the snapshot and label each rule "snapshot only". Ask the person to open an official address, save the file and share it only when the verdict turns on a rule in that document.

### Reading the sources without the scripts

An assistant that can open web pages and cannot run the script reads fewer documents, and reads them by hand:

- Open only the documents that hold the rules the verdict turns on. `rules/` gives the source and the place for each quote.
- Start with the pages that open most easily: the portal home page (S1) for the closing date, the portal FAQs on Form 1 (S3), and the rules notification on the portal (S9).
- The news list (S2) runs over nine pages. The registry gives the address of the first, and the others add `?page=%2C1` to `?page=%2C8`.
- For the Black Money Act, read the consolidated text (S19). The address of S10 is the India Code home page, which the script reads through India Code's search service.
- The site that hosts S6 and S7 refuses automated readers. Where an entry also quotes the Act, the rules or the portal FAQs for the same rule, confirm it there. Otherwise label the entry "snapshot only" and give the person the link to open.
- If your tool reports a certificate problem with a Gazette address, try the other address listed for the same document, or label the entry "snapshot only".
- Chapter IV of the Act (S8) can also be read section by section on the CBDT site, under Tax Laws & Rules, Finance Acts. On the snapshot date that copy matched the quotes taken from S8, with two differences of form: it prints the section numbers that the corrigenda (S18) correct in square brackets, and it prints each Act's number in brackets after the Act's name.
- In a long PDF, search for a few distinctive words from the quote. Entries give section, rule and question numbers, and page numbers vary between copies.

## 2. The sources

"Core" means the check cannot give a result without it.

| Id | Core | Document | Publisher | Why you need it |
|---|---|---|---|---|
| S1 | yes | e-Filing portal home page | Income Tax Department | The closing date shown to taxpayers and any extension banner |
| S2 | yes | e-Filing portal Latest News (paged) | Income Tax Department | Notifications about the scheme, including any that changes the last date |
| S3 | yes | FAQs on Form 1 of FAST-DS | Income Tax Department | The department's own summary of eligibility, categories, amounts, limits, valuation, forms and timelines |
| S4 | no | Form 1 user manual | Income Tax Department | Portal path, prerequisites, parts and annexures of Form 1, e-verification |
| S5 | no | Payment help for the scheme challan | Income Tax Department | How the amount in the Form 2 order is paid |
| S6 | yes | CBDT FAQs, first set | CBDT | Scheme dates, eligibility, categories, amounts, valuation, Forms 1 to 4, immunity, exclusions |
| S7 | yes | CBDT Supplementary FAQs | CBDT | Worked examples and clarifications. Most real cases turn on these |
| S8 | yes | Finance Act, 2026 | Parliament of India | The scheme itself (its own chapter), and the sections that amend the Black Money Act and the return-revision provisions |
| S9 | yes | Scheme Rules with Forms 1 to 4 | CBDT, on the e-Filing portal | Definitions of the valuation date and the last date, valuation of each asset type, currency conversion, limits, tolerance, the forms |
| S10 | yes | Black Money Act, 2015, current text | India Code | What happens without a declaration: definitions, tax, penalties with their provisos, prosecution |
| S11 | no | Finance (No. 2) Act, 2024 | e-Gazette | The amending section for the small-value proviso, with its commencement date |
| S12 | no | Press Information Bureau releases | PIB | Official statements on the closing date |
| S13 | no | CBDT guide on reporting foreign assets and income | Income Tax Department | How Schedule FA and Schedule FSI work, the reporting period, which forms carry them |
| S14 | no | Notified return forms ITR-1 and ITR-4 for one assessment year | CBDT | Who may use the simpler forms, which carry no foreign-asset schedule |
| S15 | no | Memorandum explaining the Finance Bill | Ministry of Finance | Background only. It is not law |
| S16 | no | Notified return form ITR-2 for one assessment year | CBDT | Exact wording of the foreign-asset question, Schedule FA and its tables, Schedule FSI and Schedule TR |
| S17 | no | Notified return form ITR-3 for one assessment year | CBDT | The same schedules, for a person with business or professional income |
| S18 | no | Corrigenda to the Finance Act, 2026 | Gazette of India | Corrections to the printed Act, including the section numbers the scheme chapter cross-refers to. Read it with S8 every time |
| S19 | no | Black Money Act, 2015, consolidated text | India Code | The whole Act in one document, as a cross-check on S10 |
| S20 | no | Form 3 user manual | Income Tax Department | How the intimation of payment is submitted, and how the portal describes the payment dates and the interest |
| S21 | no | e-Pay Tax user manual for the scheme challan | Income Tax Department | The payment steps, and what the portal says about a wrong payment |
| S22 | no | Portal FAQs on income tax returns | Income Tax Department | The time allowed for a revised return for the current assessment year |
| S23 | no | Portal help page for non-resident individuals | Income Tax Department | The portal's statement of the tests for residential status |
| S24 | no | Black Money Rules, 2015, as first notified | CBDT | How the Black Money Act values an asset when it taxes one |
| S25 | no | CBDT note on foreign asset information in the Annual Information Statement | Income Tax Department | Where a person can see what the department has received about their foreign assets |
| S26 | no | Reference rate archive | Reserve Bank of India | Reference rates by date and currency. A search form. The fetch script submits it for the days around the valuation date. For other dates, work the form when your tools can, or ask the person to, and record who read the rate |
| S27 | no | Memorandum explaining the Finance (No. 2) Bill, 2024 | Ministry of Finance | Former bank-account provisos in sections 42 and 43, paragraph 3 of the explanation of clause 156 |
| S28 | no | Income-tax Act, 1961, section 5 | Income Tax Department | Scope of total income by residential status, including the proviso for residents who are not ordinarily resident. The CBDT website's copy opens in an ordinary browser only, so a scripted check shows the entry that quotes it as not checked |
| S29 | no | ITR-2 FAQs | Income Tax Department | Question 22, date and fee bands for a revised AY 2026-27 return |

URLs and fetch notes are in `official-sources.json`. Run `python3 scripts/fetch_sources.py --list` to print the titles and addresses.

Also look for anything newer than this list:

- a later set of FAQs on the e-Filing portal or on incometaxindia.gov.in. The CBDT site lists its FAQ sets at `https://www.incometaxindia.gov.in/frequently-asked-questions-faqs`, and its other lists are at `/notifications`, `/circulars`, `/press-release` and `/what-s-new` on the same site. They need an ordinary browser;
- a later notification in S2 that amends the rules, especially the definition of the last date;
- a later press release about the scheme. `https://www.pib.gov.in/allRel.aspx` lists releases by ministry and month.

If you find one, read it, cite it by its own URL and date, and prefer it where it is more recent.

`scripts/verify_rules.py` searches saved copies of S1, S2 and S12. It lists lines that name the scheme (`KNOWN` or `NEW`) and dated news items from the snapshot date onwards (`LATER`). Read the new items and check the coverage of the listings. `SOURCE` gives the origin of each copy, `PARTIAL` shows how many pages were read, and `NOT READ` identifies a missing source. Check the current listings for later notices before relying on a deadline.

## 3. Which source wins when two disagree

1. The Act (S8) and the Rules (S9) are the law. A later amending notification overrides an earlier rule.
2. CBDT and portal FAQs explain the law. Apply the Act and Rules, and identify any inconsistent guidance that addresses the same facts. An example limited to a bank account does not restrict an Act that covers other assets.
3. For dates, the most recent official statement wins. Compare the dates of the documents.
4. India Code publishes the Black Money Act in two forms: one record for each section (S10) and one consolidated document (S19). Either can lag behind a recent amending Act, and on the snapshot date the two differed in places. Compare them, read the footnotes, and check the amending sections in S8 and S11.

## 4. What to do when a source cannot be fetched

- Tell the person which document is missing and ask them to download it in a browser and pass it with `--local <id>=<path>`. A document you downloaded yourself from the official address during the run goes in the same way. Say in the report who downloaded it, from which address and when.
- If they cannot, apply the rule from the snapshot with the label "snapshot only" and the snapshot date, and give the person the official address so they can read it themselves.
- Fill the gap only from the snapshot, which is a dated copy of official words. Memory and news articles stay out.
- If a core document is missing, say plainly which rules could not be re-checked and lower the confidence of the result.

Known quirks, as seen when this list was reviewed:

- incometaxindia.gov.in refused automated downloads, so S6 and S7 usually arrive as archived copies. The site opens in an ordinary browser. On the snapshot date the two FAQ files on the site were byte for byte the copies the snapshot was checked against: S6 with SHA-256 `4af3c12b18a10fd1f35d4bca3a187ae003ff1cb0a13df2268d0c7a05b7e4e71f`, last modified on 15 August 2026, and S7 with SHA-256 `b00b60290f1037b463853b5ee8569724bd81c2eb714d408115f2deae2435913f`, last modified on 20 November 2026. `manifest.json` records the SHA-256 of each file fetched, so a copy with the same value is the same document. Check the capture date. If the archived copy is old and a deciding rule rests on it alone, ask the person to download the current PDF. Where the same rule is also confirmed live in the Act, the Rules or the portal FAQs, the archived copy is enough.
- pib.gov.in also refused automated downloads, and it opens in an ordinary browser. It is not core. The portal home page and the Latest News list carry the same date information. On the snapshot date the release at the S12 address was dated 22 December 2026 and restated the closing date (R1.10 Note).
- Some portal addresses answer with an empty page and a normal status code when the document has moved. The fetch script checks each page for words the document should contain and marks it `failed` when they are absent.
- S8 and S9 each have a second official address in the Gazette. The fetch script tries it when the first address fails.

## 5. What does not count as a source

- News sites, chartered accountant blogs, broker help pages, forum posts and AI-generated answers. Use them only to find an official document, then read the official document.
- The rules snapshot on its own. It is a copy of official words taken on its snapshot date. It stands in for an official document only with the label "snapshot only".
- Tribunal and court decisions are official, but they are outside this skill's reading list and they cut both ways. If the person's case turns on how an officer or a tribunal would use discretion, say so and point them to a chartered accountant or tax lawyer.
