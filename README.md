# jomi-joma (জমিজমা)

An agent skill for land and property matters in Bangladesh. It gives an AI assistant the knowledge, calculators and Bengali document templates to:

- read deeds (dolil), khatians, porchas, DCRs and tax receipts, and check them against each other
- work out heirs' shares (farayez) under Sunni Hanafi, Shia, Hindu Dayabhaga and Christian rules, including a child who died first and several deaths in a row, and print a farayez sheet in Bengali, English or both
- explain mutation (namjari), registration, land tax (khajna), partition (bonton), pre-emption and the common disputes
- draft a bayna, saf kabala, heba, bonton nama, power of attorney and 16 other papers in Bengali for a deed writer to finalise
- convert land units, check prices and deadlines, and write amounts and dates the way deeds do
- look up a khatian on the public land portal (dlrms.land.gov.bd) when the assistant has a browser

It explains, checks, calculates and drafts. It does not replace a Bangladeshi advocate or licensed deed writer, and nothing it produces is legal advice.

## Install

jomi-joma follows the open [Agent Skills](https://agentskills.io) format, so it works in any assistant that reads skills. It contains no vendor-specific instructions. Pick the app you use. Everything below installs straight from this GitHub repository; the plugin is not listed in any app's public directory.

### Claude (web, desktop and mobile apps)

1. Download the plugin: [jomi-joma-main.zip](https://github.com/safatshahin/jomi-joma/archive/refs/heads/main.zip) (or on this page choose **Code > Download ZIP**).
2. In Claude on the web or in the desktop app, open **Customize > Plugins**.
3. Choose **Add > Upload plugin** and select the zip you downloaded.
4. Check that **jomi-joma** is listed and switched on.
5. Under **Settings > Capabilities**, make sure code execution and file creation is on. The calculators and the PDF and Excel output need it.

The plugin is attached to your account, so after this it is also available in the Claude mobile app. Installing has to be done on the web or desktop.

If your Claude shows **Customize > Skills** with an **Upload a skill** option instead, upload the skill-only zip described under "Skill-only zip" below.

### Claude Code

The plugin is not in Anthropic's plugin directory, and it does not need to be. This repository is its own marketplace: the first command adds the repository as a source, and the second installs the plugin from it.

```
claude plugin marketplace add safatshahin/jomi-joma
claude plugin install jomi-joma@jomi-joma-marketplace
```

To update later: `claude plugin update jomi-joma@jomi-joma-marketplace`. To remove: `claude plugin uninstall jomi-joma@jomi-joma-marketplace`.

Without the plugin system, copy the `skills/jomi-joma` folder into `~/.claude/skills/`.

### ChatGPT

1. Make the skill-only zip (see below).
2. In ChatGPT open **Plugins** in the sidebar, then the **Skills** tab.
3. Choose **Add > Upload from your computer** and select the zip.

### Codex

As with Claude Code, the repository is its own marketplace, so no directory listing is needed.

```
codex plugin marketplace add safatshahin/jomi-joma
codex plugin add jomi-joma@jomi-joma-marketplace
```

Without the plugin system, copy the `skills/jomi-joma` folder into `~/.agents/skills/`.

### Other assistants

Copy the `skills/jomi-joma` folder into the folder your assistant reads skills from (commonly `.agents/skills/` inside a project, or `~/.agents/skills/` for all projects). The assistant needs to be able to read files; to use the calculators it also needs to run Python 3.

### Skill-only zip

Some apps take a single skill instead of a plugin. Download and unzip the repository, then zip the `skills/jomi-joma` folder on its own, so that `jomi-joma/SKILL.md` is at the top of the zip. From a terminal:

```
cd skills && zip -r ../jomi-joma.zip jomi-joma -x '*/__pycache__/*'
```

### Check that it works

Start a new chat and ask: "Father died leaving a wife, two sons and a daughter, 33 decimals of land in Bangladesh. Who gets what?" The answer should give the wife 1/8, each son 7/20 and the daughter 7/40, and say it used the calculator.

### Requirements

- Python 3.8 or later for the calculators (standard library only). Claude and ChatGPT run this for you when code execution is on.
- Optional: `openpyxl` for Excel output and `python-docx` for Word output.
- Optional: Chrome, Chromium, Edge or LibreOffice for PDF output. Without one, the skill gives an HTML file to print to PDF from a browser.

## Try it

Ask the assistant things like:

- "My father died in 2019 leaving my mother, two sons and three daughters. One brother died last year leaving a wife and a son. Who gets what of 33 decimals? Make a farayez sheet in Bengali and English."
- (with a photo) "Read this dolil and tell me the deed number, khatian, dag and boundaries."
- "Draft a bayna for 5 decimals at 8 lakh per decimal, 20 lakh paid today, balance in 90 days."
- "I live abroad. How do I get mutation done for land I inherited?"
- "A co-sharer sold his share to an outsider last month. Can I pre-empt, and what do I have to deposit?"

More test prompts are in `tests/prompts.md`.

## What is in the repository

```
skills/jomi-joma/
  SKILL.md                    entry point: how to work and which reference to open
  references/                 18 topic files, read only when needed
  scripts/inheritance.py      heirs' shares; notes in English or Bengali
  scripts/farayez_sheet.py    farayez sheet by branch as PDF, Excel, HTML or CSV, bn / en / both
  scripts/land_calc.py        units, shares, ana-gonda, prices, deadlines, Bangla dates,
                              Bengali number words, pre-emption deposit, registration cost
  scripts/render_document.py  filled template -> PDF, HTML and .docx with a draft watermark
  scripts/pdf_out.py          HTML -> PDF through Chrome/Chromium/Edge, WeasyPrint or LibreOffice
  assets/templates/           21 Bengali templates for deeds, notices and applications
  assets/family-example.json  example family file
  agents/openai.yaml          display details for ChatGPT and Codex (ignored elsewhere)
tests/
  test_scripts.py             calculator, sheet and template checks
  test_robustness.py          4,000 random families, note translations, bad-input handling
  prompts.md                  prompts for end-to-end trials
.claude-plugin/               Claude plugin and marketplace manifests, icon
plugin.json, .agents/plugins/ Codex / ChatGPT plugin and marketplace manifests
```

## Use the scripts directly

Python 3.8 or later, standard library only. `openpyxl` adds `.xlsx` output and `python-docx` adds `.docx`; without them HTML and CSV are still written.

```
cd skills/jomi-joma
python3 scripts/inheritance.py --quick "wife=1,son=2,daughter=3" --area 33
python3 scripts/inheritance.py assets/family-example.json --trace --lang bn
python3 scripts/farayez_sheet.py assets/family-example.json --lang both --pdf --xlsx
python3 scripts/land_calc.py convert 58 decimal
python3 scripts/land_calc.py words 2669520
python3 scripts/land_calc.py deadline 2026-12-20 --months 2
cp assets/templates/bayna-nama.md my-bayna.md      # fill the {{placeholders}}
python3 scripts/render_document.py my-bayna.md --docx
```

`--pdf` needs Chrome, Chromium or Edge (or WeasyPrint, or LibreOffice) on the machine; without one, the HTML files print to PDF from any browser with correct Bengali shaping. A family file can carry `names_en` or `names_bn` maps so the same family prints with names in either script.

## Tests

```
python3 tests/test_scripts.py
python3 tests/test_robustness.py
agentskills validate skills/jomi-joma        # pip install skills-ref
claude plugin validate --strict .            # if you use Claude Code
```

`test_robustness.py` checks that shares always add up to exactly 1 across 4,000 random families under all four laws, that every calculation note has Bengali wording, and that malformed input ends in a plain message.

## Sources and currency

Statutory points were checked against `bdlaws.minlaw.gov.bd` in December 2026, including the Registration (Amendment) Act 2026, the Land Development Tax Act 2023 and the Land Crime Prevention and Remedy Act 2023. Fees and procedures came from Ministry of Land announcements and national press in 2026. Each reference says which points were checked and which are general knowledge to confirm. Statute text is not copied here; the references summarise and cite by Act and section.

Fees, tax rates and portal steps change. The skill tells the assistant to confirm them on official sites before quoting them as current. Review the references after each national budget (June) and whenever a land or registration law is amended.

## Known limits

- Inheritance: Sunni Hanafi in full for the common heirs; Shia class I and siblings (not grandparents or class III); Hindu Dayabhaga for a male owner as far as brother's sons (not stridhan or Mitakshara); common Christian cases. No distant kindred, bequests or missing persons. Shia and Hindu output is an outline for a scholar or advocate to confirm.
- Templates are drafts. Wording varies by sub-registry; mirror a recent local deed where one is available.
- No case-law database.
- The public khatian summary is free; full copies, mutation and tax need the owner's own login and payment, which the skill leaves to the owner.
- Chittagong Hill Tracts land follows a separate regime that the skill only flags.
- Local units (kani, pakhi, non-standard bigha) must be supplied by the user.

## What the scripts run, send and fetch

- The scripts read the files you give them and write output files beside them. They send nothing anywhere.
- `--pdf` starts a program already installed on the machine (Chrome, Chromium, Edge or Brave in headless mode, or LibreOffice) to print a local HTML file to PDF. Nothing is downloaded or installed.
- The generated HTML files contain a link to Google Fonts for the Noto Bengali typeface, so opening one in a browser fetches that font. Printing to PDF uses a Bengali font installed on the machine, or that linked font when online; the script warns if the PDF ends up without one.
- The skill asks the assistant to confirm current fees on official Bangladesh government sites and, when a browser is available, to look up public khatian records on dlrms.land.gov.bd. It never logs in, pays or submits anything there.

## Privacy

Family files, deeds and generated sheets hold names, ID numbers and addresses. Keep them outside this repository; nothing in the skill sends them anywhere.

## Contributing

Corrections from advocates, deed writers and surveyors are especially welcome. Please cite the Act and section, circular or official page for any change of law or fee, and run the tests before opening a pull request.

## Licence

MIT, copyright A K M Safat Shahin. Free to use, change and share; see `LICENSE`.
