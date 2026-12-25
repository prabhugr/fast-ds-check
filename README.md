# ![FAST-DS Check](assets/fast-ds-banner.svg)

FAST-DS Check helps you work out whether India’s voluntary foreign asset disclosure scheme (FAST-DS 2026) may apply to you. If you received shares from an overseas employer, for example, it compares your stock plan statement with your filed Indian income tax return to see whether you reported the shares and any dividends.

The report shows which years have a possible gap and which filing options fit your circumstances. It cites the relevant return entries, supporting statements and official guidance so your chartered accountant (CA) can verify the findings and help you decide whether to file.

> **Dates.** The rules in this repository were taken from the official documents on 25 December 2026. On that day the official portal showed the Form 1 window closing on 31 December 2026. See the [e-filing portal home page](https://www.incometax.gov.in/iec/foportal/) for the current position.

This independent open-source project has no government affiliation and gives no tax or legal advice.

## What it does

Open [the single-file guide](single-file/fast-ds-check.md) on GitHub and select **Download raw file**. Attach the downloaded file in your assistant’s chat and ask, “Could FAST-DS apply to me? Help me check my returns.” See [Install](#install) for other ways to use the skill.

Start with what you remember. A hosted assistant processes anything you paste or attach under its provider’s terms. If a record is needed, share only the relevant pages or entries and redact your PAN, account numbers and other identifiers first.

Ask your assistant in your own words. For example:

- "Do I need to file FAST-DS? I have shares from my employer's stock plan and they were never in Schedule FA."
- "I got a message from the tax department about foreign assets. Can you check my returns?"
- "A forward says the deadline was extended and small holdings are exempt. Is that right?"

The assistant then works through these steps:

1. It asks what foreign assets or income you had. If your answers rule out a reporting gap, the check ends there.
2. It loads the rules and checks the quoted passages against the official documents.
3. It takes your facts in whatever form you have them: your answers, pasted text, returns in PDF or JSON, statements, screenshots, or the portal in a session you have signed in to.
4. It compares what you held with what your returns reported, year by year.
5. It explains whether FAST-DS appears to apply, what other routes may be available and which records could change the finding. When the facts support an estimate, it shows the cost and how it was calculated.

The five preliminary findings are NO GAP FOUND, SCHEME NOT AVAILABLE, DECLARATION INDICATED, ANOTHER ROUTE MAY COVER IT and CANNOT CONCLUDE YET.

Each material rule comes with a quotation, its source and a retrieval status. The assistant must separately review the legal meaning and the assumptions behind each calculation.

The scheme is voluntary. The skill sets out what the documents provide and leaves the choice to you. Submitting Form 1, e-verifying it and paying are steps you take yourself.

## How it keeps to the official text

| Layer | Where | What it does |
|---|---|---|
| Rules | `references/rules.md` and `references/rules/` | One file per rule group. Each entry gives the rule in plain language and cites the passage supporting it. The index lists the current entries. |
| Live check | `scripts/fetch_sources.py` and `scripts/verify_rules.py` | Downloads the official documents, looks for every quote in them, and lists the items on the official news pages that are newer than the rules file. |
| Method | `questionnaire.md`, `documents.md`, `decision-flow.md`, `report-template.md` | How to gather the facts, find the gap, compare the routes and write the answer. |

When the official text and the rules file differ, the official text wins and the report marks the rule as changed. An assistant with no web access works from the rules file and labels each rule "snapshot only" with the snapshot date.

The official documents come from these publishers: the Income Tax Department's e-filing portal (incometax.gov.in), the Central Board of Direct Taxes (incometaxindia.gov.in), Parliament (sansad.in), the Gazette of India (egazette.gov.in), India Code (indiacode.gov.in), the Press Information Bureau (pib.gov.in), the Union Budget site (indiabudget.gov.in) and the Reserve Bank of India (rbi.org.in). The full list with addresses is in [`official-sources.json`](skills/fast-ds-check/references/official-sources.json). News sites, blogs and other AI answers do not count as sources.

## Install

### Claude Code

As a plugin:

```
/plugin marketplace add prabhugr/fast-ds-check
/plugin install fast-ds-check@fast-ds-check
```

Then run `/reload-plugins` or start a new session. Ask your question, or call the skill directly with `/fast-ds-check:fast-ds-check`.

By hand: copy the folder `skills/fast-ds-check` into `~/.claude/skills/` for all your projects, or into `.claude/skills/` inside one project. Call it with `/fast-ds-check`.

### Claude apps

Zip the skill folder so that `fast-ds-check/` sits at the top of the archive, then upload it as a custom skill. Code execution has to be turned on in the Claude settings. Anthropic's guide: [Using Skills in Claude](https://support.claude.com/en/articles/12512180-using-skills-in-claude).

```
cd skills && zip -r fast-ds-check.zip fast-ds-check
```

The sandbox in the Claude apps may block downloads from government websites. The skill then checks the rules by opening the official pages, or works from the rules file, and labels each rule to match.

### Other assistants that support Agent Skills

The skill follows the open [Agent Skills](https://agentskills.io) format. Three ways to install it:

1. **Installer.** `npx skills add prabhugr/fast-ds-check` finds the skill, asks which assistants to install it for, and installs it into the current project. Add `-g` to install it for all your projects. It needs Node.js 22.20 or later and sends anonymous usage telemetry unless you set `DISABLE_TELEMETRY=1`. Details: [vercel-labs/skills](https://github.com/vercel-labs/skills).
2. **GitHub CLI.** `gh skill install prabhugr/fast-ds-check fast-ds-check` (in public preview, GitHub CLI 2.90.0 or later).
3. **Copy the folder.** Copy `skills/fast-ds-check` into the skills folder your assistant reads.

Skills folders, as each vendor documented them on 25 December 2026:

| Assistant | For all your projects | For one project | Vendor page |
|---|---|---|---|
| OpenAI Codex CLI | `~/.agents/skills/` | `.agents/skills/` | [Codex skills](https://developers.openai.com/codex/skills) |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` | [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| GitHub Copilot CLI | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/`, `.claude/skills/` or `.agents/skills/` | [Copilot CLI skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| GitHub Copilot in VS Code | `~/.copilot/skills/` | `.github/skills/` | [VS Code agent skills](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) |
| Kiro | `~/.kiro/skills/` | `.kiro/skills/` | [Kiro skills](https://kiro.dev/docs/skills/) |
| opencode | `~/.config/opencode/skills/`, `~/.claude/skills/` or `~/.agents/skills/` | `.opencode/skills/`, `.claude/skills/` or `.agents/skills/` | [opencode skills](https://opencode.ai/docs/skills/) |
| Goose | `~/.agents/skills/` | `.agents/skills/` | [Goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills/) |
| Amp | `~/.config/agents/skills/` | `.agents/skills/` | [Amp skills](https://ampcode.com/docs/customize/skills) |

Many other assistants read `~/.agents/skills/` and `.agents/skills/` as well. Check your assistant's own documentation if it is not in the table.

### Any other assistant

- **One file.** Attach [the single-file guide](single-file/fast-ds-check.md) and ask whether FAST-DS might apply to your holdings or income. It includes core rules, entries referenced directly by the method, and every quotation for each included entry. The full library and helper scripts are in the repository.
- **The repository itself.** Clone it and start your assistant in the folder. `AGENTS.md` and `CLAUDE.md` at the top point the assistant to the skill.

## What you need

- An AI assistant. One that can run Python and reach the web gives the strongest result, because it can check every rule against the official sites. Others still work, with each rule labelled by how it was checked.
- Python 3.8 or later for the helper scripts. They use the standard library only. Checking quotes in PDF documents also needs `pdftotext` (Poppler) or `pypdf`, and about three quarters of the quotes sit in PDFs.
- Your own records, as far as you have them: the returns you filed, statements for the foreign holdings, the salary certificate if shares came from an employer, and records of money sent abroad. The assistant asks only for what your answers call for.

## Privacy

- The source downloader requests public documents from the listed government sites and their archived copies. Its requests use public document addresses, legislation identifiers and fixed search dates for the Reserve Bank of India’s exchange rates. Your tax records and identifiers stay out of these requests.
- It tells the assistant to keep PAN, account numbers and other identifiers out of web searches and URLs, to send a document to an outside service only after you agree, to mask identifiers in anything it writes, and to write files only in a folder you agree to.
- Keep your tax documents in a private folder outside the repository. The repository’s `.gitignore` covers `fast-ds-check-work/` and the default report name in this checkout. Keep tax records out of GitHub issues and pull requests.
- If a PDF needs a password, open it yourself in a PDF reader on your device and share the relevant redacted pages or figures. Keep passwords and one-time codes out of the chat.
- The example return and holding statement use invented figures. The repository contains no taxpayer records.

## Repository layout

```
skills/fast-ds-check/
  SKILL.md                    the guide the assistant follows
  references/
    rules.md                  index of the rules, with the snapshot date
    rules/R01.md to R26.md    the rules, with exact quotes and sources
    official-sources.json     addresses of the official documents
    official-sources.md       what each source is, and which one prevails
    rule-map.md               where each rule sits in the official documents
    questionnaire.md          what to ask, and the facts tables
    documents.md              which records carry which facts
    decision-flow.md          from facts to verdict
    report-template.md        the shape of the answer
  scripts/
    fetch_sources.py          download the official documents
    verify_rules.py           check every quote against them
    amounts.py                conversions, totals, amount payable
    due_dates.py              today's date in India, dates after Form 1
single-file/fast-ds-check.md  the guide and the core rules in one file
evals/evals.json              invented test scenarios
evals/check.py                prints a scored scenario and scores an assistant's answer
evals/fixtures/               invented records for the scored scenarios
tests/                        offline tests
tools/build_rules_index.py    rebuilds the entry list in rules.md
tools/build_single_file.py    rebuilds the single-file edition
AGENTS.md, CLAUDE.md          entry points for assistants opened in this folder
.claude-plugin/               Claude Code plugin and marketplace manifests
```

## Keeping the rules current

Rules change by notification. To update the rules file:

1. Fetch the documents and run the check:
   ```
   python3 skills/fast-ds-check/scripts/fetch_sources.py --out fast-ds-check-work/sources
   python3 skills/fast-ds-check/scripts/verify_rules.py --sources fast-ds-check-work/sources
   ```
2. Read every news item the check marks `NEW` or `LATER`, and every rule it marks `READ THE SOURCE`.
3. Edit the group file under `references/rules/`. Each entry needs an exact quote from an official document. Update the snapshot date at the top of `references/rules.md`.
4. Rebuild the entry list and the single-file edition, then run the tests:
   ```
   python3 tools/build_rules_index.py
   python3 tools/build_single_file.py
   python3 -m unittest discover -s tests -v
   ```

Contributions are welcome under the same rules: official sources only, quotes word for word, no personal data.

## Testing the check

The offline tests exercise the scripts, rule files and downloadable guide. To evaluate an assistant on a fictional return, run `python3 evals/check.py prompt 6` and give its output to a fresh session with the skill. Save the JSON answer and run `python3 evals/check.py score 6 answer.json`. Repeat for the other scored cases in `evals/evals.json`. The score checks the specified findings. Review the accompanying explanation and citations separately.

## Limits

- The skill covers the scheme, related Black Money Act provisions and the basics of Schedule FA. It uses the residential status given for each year and flags unsettled questions about status or tax treatment. Exchange-control rules, overseas tax law and reassessment under the Income-tax Act are outside its scope.
- Where two official documents differ, or the text is silent, the skill says so and leaves the question open.
- Assistants differ in what they can read and run. The report states how each rule was checked, so you can see how far to rely on it.
- After the closing date the skill still tells you whether a gap exists and what the official documents say for a person who did not declare.

## License

MIT for the code and the text written for this project. See [LICENSE](LICENSE). Passages quoted from Acts, rules, notifications and FAQs remain the work of their publishers and are reproduced here for reference.
