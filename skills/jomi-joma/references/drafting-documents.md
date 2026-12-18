# Drafting documents

Use this when the user wants a document produced: a farayez sheet, a bayna, sale deed, heba, partition deed, power of attorney, a notice, receipt or an application.

## What you can produce

| Document | Template in `assets/templates/` | Tooling |
|---|---|---|
| Farayez sheet (ফারায়েজ), heirs' shares by branch | generated, no template | `scripts/farayez_sheet.py` |
| Contract for sale (বায়নানামা) | `bayna-nama.md` | render |
| Sale deed (সাফ-কবলা) | `saf-kabala.md` | render |
| Heba declaration (হেবার ঘোষণাপত্র) | `heba-ghoshona.md` (+ sale deed items) | render |
| Partition deed (বণ্টননামা) | `bonton-nama.md` | render, with farayez sheet attached |
| Power of attorney (আমমোক্তারনামা) | `ammoktarnama.md` | render |
| Heba-bil-ewaz (হেবা-বিল-এওয়াজ) | `heba-bil-ewaz.md` (+ sale deed items) | render |
| Exchange deed (এওয়াজ / বিনিময়) | `ewaz-dolil.md` | render |
| Private mortgage deed (বন্ধকী দলিল) | `bondhoki-dolil.md` | render |
| Will (অছিয়তনামা) | `osiyotnama.md` | render |
| Lease / tenancy agreement (ইজারা / ভাড়া চুক্তি) | `ijara-chukti.md` | render |
| Release of a share (না-দাবি দলিল) | `na-dabi-dolil.md` | render |
| Rectification of a deed (ভ্রম সংশোধন দলিল) | `bhrom-songshodhon-dolil.md` | render |
| Cancellation of a bayna (বায়নানামা বাতিল) | `bayna-batil-dolil.md` | render |
| Revocation of a power of attorney | `ammoktarnama-batil.md` | render |
| Offer to co-sharers and no-objection (অনাপত্তি পত্র) | `onapotti-potro.md` | render, no watermark |
| Money receipt (টাকা প্রাপ্তি রশিদ) | `taka-prapti-roshid.md` | render, no watermark |
| Family memorandum before partition or sale | `paribarik-somjhota.md` | render, no watermark |
| Warish certificate application | `warish-sonod-abedon.md` | render, no watermark |
| Certified copy of a deed (নকল) application | `nokol-abedon.md` | render, no watermark |
| Record correction / miss case application | `miss-case-abedon.md` | render, no watermark |
| E-namjari data worksheet | `namjari-tothyo-chhok.md` | render, no watermark |

Each template opens with a comment block stating when to use it and the legal conditions: read it before filling. For a kind of document with no template (trust or wakf deed, developer agreement, court pleadings), adapt the nearest template's structure, say that it was adapted, and flag it for closer professional review. Bank mortgages and loan papers use the bank's own forms.

## The status of what you produce

Deeds and contracts you draft are **working drafts**. A registered instrument has to be finalised by a licensed deed writer (দলিল লেখক) or advocate, on stamp paper, in the registry's current format, with originals in hand. Say this once when delivering, keep the "খসড়া" watermark on, and list what remains for the professional. Sheets, receipts, notices, worksheets and applications are the family's own papers: no watermark, but still check facts.

The deed templates follow the 22-item "সম্পত্তি হস্তান্তর দলিল" layout that sub-registry offices publish (office name; summary; receiver; giver; attorney or guardian; power of attorney details; 25-year ownership history; multiple receivers; multiple givers; date; schedule; boundaries; area; payment; sketch map; kabuliyat; signatures; witnesses; identifier; deed writer and market value declaration; affidavit; sub-registrar). Local offices vary in wording: if the user has a recent deed from the same office, mirror it.

## Workflow

1. **Collect facts into a table first.** If the user asked for the file outright, draft straight away with visible blanks and put the facts table and the open questions in your message alongside it; otherwise show the table before drafting. The facts: parties (name exactly as on the NID, father or husband, mother, date of birth, NID, religion, occupation, addresses); land (district, upazila, sub-registry, union, mouza, J.L., every khatian and dag with its survey, class, total and transferred area, boundaries); title (how the giver owns it, with deed numbers, dates, mutation case and khatian, latest tax receipt); money (rate, total, advance, mode, dates); special facts (attorney, guardian, co-sharers, undivided share).
2. **Take facts only from the user or their documents.** Never invent a khatian, dag, deed number, NID, date, boundary or name to make a draft look complete. Where something is missing or unreadable, leave the `{{placeholder}}` or write `[________ : কী দরকার]` and list it under "still needed".
   Reasonable inferences are allowed when flagged, not silent: the sub-registry and upazila from the land's stated mouza and area; a Bengali spelling of a name given in Latin letters (mark it "এনআইডি অনুযায়ী বানান মিলাইয়া নিন"); a numeric date read day-first (say so). Shares among sellers that the user did not state are never filled in as fact: show them as blanks or as "equal shares, to be confirmed". Religion is not inferred into the religion field; choose the opening invocation from what the user has said, and if nothing was said use a neutral opening and note it.
   For inherited land where the user states the shares ("two brothers, half each"), ask or flag who else survived the owner (widow, daughters, parents, a dead child's children). Mutation in the sellers' names does not prove there were no other heirs.
3. **Run the arithmetic.** Amounts in Bengali digits and words come from `land_calc.py words` (or the Bengali lines `price` prints), and the Bengali calendar date from `land_calc.py bndate`: do not write these by hand. Shares with `inheritance.py` or `farayez_sheet.py`; price, balance and percentages with `land_calc.py price`; areas with `sum` and `share`; deadlines with `deadline` and write the calendar date into the draft.
4. **Fill and adapt the template** into a new file in the working directory (never edit the template). The templates are skeletons: rewrite recitals and clauses that do not fit the facts (each template's comment block says which), and add rows or clauses the facts need. Remove the top comment block. Keep `>` note lines only where the user still has to decide something.
5. **Check the draft against the law** using the matching reference: `deeds-and-transfers.md` (what each deed needs), `buying-and-selling.md` (bayna checklist), `partition-and-co-sharers.md`, `registration-and-costs.md` (time limits). Fix or flag every gap.
6. **Render:** `python3 scripts/render_document.py draft.md --pdf --docx` (the PDF is what the user takes to the deed writer; the .docx is for editing)
7. **Deliver** the file with: one-line description; the "still needed" list; what the deed writer or office must add (numbers, stamp, sketch map, affidavit, photos, thumb impressions); the registration deadline and estimated cost if relevant.

## Farayez sheet

```
python3 scripts/farayez_sheet.py family.json --xlsx --csv
python3 scripts/farayez_sheet.py family.json --lang en
python3 scripts/farayez_sheet.py family.json --lang both      # writes <out>-bn and <out>-en
python3 scripts/farayez_sheet.py family.json --not-selling "Name A,Name B" --rate 800000
python3 scripts/farayez_sheet.py family.json --not-selling "Name A,Name B" --sale-total 2669520 --advance 800000 --sign sellers
```

Money in a sale: when a bayna or deed fixes the price, pass that figure with `--sale-total` (and the advance with `--advance`) so each seller's amount is the agreed total divided by shares in whole taka, adding up exactly. `--rate` multiplies each exact share by the rate instead, which can differ from the deed's total by a few taka because the deed rounds the area. `--sign sellers` keeps heirs who are not selling off the signature block. `--sign none` leaves the signature block out when the sheet is only for working out shares and money.

Format: hand the user a PDF or an Excel file, not the HTML. `--pdf` prints the sheet to PDF using a Bengali font on the machine (if the script warns that none was embedded, open the PDF and check the letters before sending it, and give the Excel file instead if they show as boxes); `--xlsx` writes the whole sheet as a formatted Excel workbook (plots, shares by branch, sellers and their money, assumptions) with percentages, land and totals as formulas. Give the PDF for reading, printing and sharing, the Excel file when the family will keep working on the figures, and both when unsure. The HTML is the intermediate file the PDF is printed from; send it only when no PDF engine is available (the script says so), with the instruction to open it in a browser and choose Print > Save as PDF.

Sale expenses: when costs of the sale (commission, mutation and deed costs someone paid, a reserve for later costs) are to come out before the money is divided, pass each with `--deduct "Label=amount"`. The sheet lists them, takes them off the price and shows each seller's gross amount, share of the deductions and net amount, so every seller bears the costs in proportion to their share. Add `--deduct-columns` when the family wants to see each expense separately against every seller; the sheet then prints in landscape. That is the usual arrangement, but it is the sellers' choice: ask whether everyone agreed to share the costs this way, and note that any unspent reserve is to be divided later in the same proportions.

Land dag by dag: when the estate has more than one plot, heirs hold their share in every plot, not in a lump. `--by-plot` adds a land column for each dag beside the total, which is what a deed's schedule or a partition needs. Use it whenever the plots differ in kind or value (a pond and a homestead), or the family asks who holds how much of which dag.

Language of the sheet: everything the script prints (headings, relations, law, calculation notes, digits) follows `--lang`. What the family file supplies prints as written, so for a sheet in both languages add to the family file:

- `"names_en": {"রহিম উদ্দিন": "Rahim Uddin", ...}` (or `"names_bn"` when the file is written in English): a map applied to every name, the owner and place names in that language's sheet. Say that the other-script spellings are transliterations to be matched to the NID.
- `"notes_bn": [...]` and `"notes_en": [...]`: the family-specific assumptions in each language (plain `"notes"` is used when these are absent).

Default to the language the user writes in; offer both when the sheet is going to relatives in Bangladesh and abroad. `inheritance.py --lang bn` prints the calculation notes in Bengali for quoting in a Bengali reply.

When rebuilding a sheet from someone else's list, keep their names as written, label any person the list does not name ("মৃত পুত্র-১") and list what must be filled in before signing.

Build `family.json` as described in `inheritance.md` (see `assets/family-example.json`), adding `estate.plots` (khatian, dag, area per plot), mouza details, `propositus`, and `propositus_died`. The sheet lists the plots, each branch with subtotals, a consolidated total per person (split into selling and not-selling groups when given), the assumptions, calculation notes and signature lines. Bengali by default; names appear as typed, so type them in Bengali for a Bengali sheet.

Before sending: confirm the order of deaths and the heir list with the user, and state them in your message. If part of the family is not taking part in a sale, the sellers' combined area in the sheet is the exact figure; a deed may state it rounded to four places, and the price in the deed must then be that stated area times the rate.

## Language and style in Bengali drafts

- Deeds use formal sadhu-style legal Bengali ("করিলাম", "হইল", "বটে"); keep it, since registries and courts expect it. Applications and letters use polite standard Bengali.
- If the date the user wants on the draft is not today, date it as asked and say that it must carry the real signing date and that every deadline moves with it. When a deadline lands on a Friday or Saturday (`land_calc.py deadline` flags it), for a deadline set by law (the 60 days to register a bayna, a limitation period) plan on the preceding working day and say so; for a date the parties choose (paying the balance) write the date and add "উক্ত দিন সরকারি ছুটি হইলে পরবর্তী কর্মদিবস" if they agree.
- Bengali digits throughout; amounts in figures followed by words in brackets; areas in figures and words; dates in both calendars where the template asks.
- The opening invocation ("পরম করুণাময় আল্লাহর নামে") suits Muslim parties; for others use a neutral opening or the parties' own custom.
- Names, father's names and addresses exactly as on the NID. If documents spell a name differently, write "... ওরফে ..." or note the variants for the deed writer; do not silently pick one.
- Use "অবিভক্ত অংশ" language for an undivided share; do not write boundaries for a piece that has not been partitioned.

## Things to refuse or redirect

- Stating a price below the real one, back-dating, or adding a false recital of possession, payment or relationship.
- Naming someone as owner, heir or attorney without the document that makes them so; leaving out a co-sharer or heir.
- A heba or family deed used to disguise a sale to avoid tax or pre-emption.
- A Muslim will that gives more than one third, or gives to an heir without the others' consent, presented as if it were effective.
- A release (না-দাবি) for someone who has not been told what share and value is being given up.
- A power of attorney "from" someone who has not asked for it, or for a person who has died.
- Anything meant to pass as an official certificate, khatian, receipt or court order. You draft applications *to* offices, never documents that appear to come *from* them.

Explain the lawful route and offer the honest version.

## After the document

Tell the user the next steps in order. For a bayna: sign, register within 60 days, pay as scheduled with receipts, seller completes mutation and tax, sale deed, buyer's mutation. For a partition deed: all sign, register, each applies for separate mutation. For a power of attorney from abroad: mission, MoFA within two months, stamping, registration. For applications: where to file, fee, what to bring, expected time.
