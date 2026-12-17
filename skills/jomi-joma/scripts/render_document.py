#!/usr/bin/env python3
"""Turn a filled draft (simple Markdown, Bengali or English) into a
print-ready HTML file, and a .docx too when python-docx is installed.

  render_document.py draft.md                    -> draft.html
  render_document.py draft.md --docx             -> also draft.docx
  render_document.py draft.md --paper legal --no-watermark
  render_document.py draft.md --title "বায়নানামা" --out out/bayna.html

Supported Markdown: # headings, paragraphs, **bold**, - and 1. lists,
| tables |, --- rules, > notes (shown as drafter's notes, not printed),
and lines made of underscores for signature rules. Lines starting with
"<!--" are comments and are dropped. HTML opens in any browser and prints
to PDF with correct Bengali shaping, which most PDF libraries get wrong.

The run prints a STILL NEEDED list of every unfilled {{placeholder}} and
[________ : what is needed] blank: pass that list on to the user.
The HTML is the primary output (true watermark, blanks highlighted); the .docx
is a plain editable copy with a draft line at the top.

A "খসড়া / DRAFT" watermark is on by default: a registered deed must be
finalised by a licensed deed writer or advocate in the registry's format.
"""
import argparse
import html
import os
import re
import sys

BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")

CSS = """
@page { size: %(paper)s; margin: 22mm 20mm 22mm 24mm; }
* { box-sizing: border-box; }
body { font-family: 'Noto Serif Bengali', 'SolaimanLipi', 'Kalpurush',
  'Noto Sans Bengali', 'Vrinda', 'Nirmala UI', serif; font-size: 13pt;
  line-height: 1.75; color: #111; max-width: 800px; margin: 24px auto;
  padding: 0 16px; }
h1 { text-align: center; font-size: 20pt; margin: 0 0 6px; }
h2 { font-size: 14.5pt; margin: 22px 0 6px; border-bottom: 1px solid #999;
  padding-bottom: 2px; }
h3 { font-size: 13pt; margin: 16px 0 4px; }
p { margin: 8px 0; text-align: justify; }
table { border-collapse: collapse; width: 100%%; margin: 10px 0; font-size: 12pt; }
th, td { border: 1px solid #444; padding: 5px 8px; vertical-align: top; }
th { background: #eee; }
td.num { text-align: right; white-space: nowrap; }
hr { border: 0; border-top: 1px solid #999; margin: 18px 0; }
.sig { margin-top: 36px; }
.note { background: #fff7d6; border-left: 4px solid #d9a400; padding: 6px 10px;
  font-size: 10.5pt; font-family: sans-serif; margin: 8px 0; }
.blank { background: #ffe9e9; padding: 0 4px; border-bottom: 1px dotted #c00; }
.wm { position: fixed; top: 38%%; left: 0; right: 0; text-align: center;
  font-size: 90pt; color: rgba(200,0,0,.10); transform: rotate(-28deg);
  pointer-events: none; z-index: 0; font-family: sans-serif; }
.foot { margin-top: 28px; font-size: 9.5pt; color: #555; font-family: sans-serif;
  border-top: 1px solid #ccc; padding-top: 6px; }
@media print { body { margin: 0; max-width: none; padding: 0; }
  .note { display: none; } .blank { background: none; }
  h2 { break-after: avoid; } table, .sig { break-inside: avoid; } }
"""


def inline(text):
    t = html.escape(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = t.replace("`", "").replace("[ ]", "☐").replace("[x]", "☑")
    # unfilled placeholders and blanks stand out on screen
    t = re.sub(r"(\{\{[^}]*\}\}|\[[^\]]*__+[^\]]*\]|_{4,}|\.{6,})",
               r'<span class="blank">\1</span>', t)
    t = re.sub(r" {2,}", lambda m: "&nbsp;" * len(m.group(0)), t)
    return t


PLACEHOLDER = re.compile(r"\{\{([^}]*)\}\}")
BRACKET_BLANK = re.compile(r"\[_{3,}\s*:?\s*([^\]]*)\]")


def is_signature(val):
    # a signature line starts with the rule itself or ends with one after a label
    v = val.strip()
    return ("[__" not in v and len(v) < 240 and
            bool(re.match(r"_{6,}", v) or re.search(r"(স্বাক্ষর|টিপসহি|Signature)\s*[:：-]?\s*_{6,}\s*$", v)))


def is_num(cell):
    return bool(re.fullmatch(r"[\s০-৯0-9.,/%৳\-]+", cell)) and cell.strip() != ""


def to_blocks(lines):
    """Parse into a list of (kind, payload)."""
    blocks, para, i = [], [], 0

    def flush():
        if para:
            blocks.append(("p", "\n".join(para)))
            para.clear()

    while i < len(lines):
        ln = lines[i].rstrip("\n")
        s = ln.strip()
        if s.startswith("<!--"):
            while "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if not s:
            flush(); i += 1; continue
        m = re.match(r"(#{1,3})\s+(.*)", s)
        if m:
            flush(); blocks.append((f"h{len(m.group(1))}", m.group(2))); i += 1; continue
        if re.fullmatch(r"-{3,}|\*{3,}", s):
            flush(); blocks.append(("hr", "")); i += 1; continue
        if s.startswith(">"):
            flush(); blocks.append(("note", s.lstrip("> ").strip())); i += 1; continue
        if s.startswith("|"):
            flush(); rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            blocks.append(("table", rows)); continue
        m = re.match(r"([-*]|\d+[.)]|[০-৯]+[.)।])\s+(.*)", s)
        if m:
            flush(); items = []; ordered = not m.group(1) in "-*"
            while i < len(lines):
                mm = re.match(r"\s*([-*]|\d+[.)]|[০-৯]+[.)।])\s+(.*)", lines[i])
                if not mm:
                    break
                items.append((mm.group(1), mm.group(2).strip())); i += 1
            blocks.append(("ol" if ordered else "ul", items)); continue
        para.append(s); i += 1
    flush()
    return blocks


def to_html(blocks, title, paper, watermark, footer):
    out = ["<!DOCTYPE html>", '<html lang="bn"><head><meta charset="utf-8">',
           f"<title>{html.escape(title)}</title>",
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
           'family=Noto+Serif+Bengali:wght@400;700&display=swap">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           "<style>" + CSS % {"paper": paper} + "</style></head><body>"]
    if watermark:
        out.append('<div class="wm">খসড়া</div>')
    for kind, val in blocks:
        if kind in ("h1", "h2", "h3"):
            out.append(f"<{kind}>{inline(val)}</{kind}>")
        elif kind == "p":
            cls = ' class="sig"' if is_signature(val) else ""
            out.append(f"<p{cls}>" + "<br>".join(inline(x) for x in val.split("\n")) + "</p>")
        elif kind == "hr":
            out.append("<hr>")
        elif kind == "note":
            out.append(f'<div class="note">{inline(val)}</div>')
        elif kind == "table":
            out.append("<table>")
            for r, row in enumerate(val):
                tag = "th" if r == 0 else "td"
                cells = "".join(
                    f'<{tag}{" class=num" if tag == "td" and is_num(c) else ""}>'
                    f"{inline(c)}</{tag}>" for c in row)
                out.append(f"<tr>{cells}</tr>")
            out.append("</table>")
        elif kind in ("ul", "ol"):
            if kind == "ul":
                out.append("<ul>" + "".join(f"<li>{inline(t)}</li>" for _, t in val) + "</ul>")
            else:  # keep the author's own numbering (Bengali or Latin)
                out.append('<div>' + "".join(
                    f'<p style="margin-left:2em;text-indent:-2em">{html.escape(n)} {inline(t)}</p>'
                    for n, t in val) + "</div>")
    if footer:
        out.append(f'<div class="foot">{html.escape(footer)}</div>')
    out.append("</body></html>")
    return "\n".join(out)


def to_docx(blocks, path, title, watermark, footer, paper="A4"):
    try:
        import docx
        from docx.shared import Pt
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        return False
    from docx.oxml.ns import qn
    from docx.shared import Mm
    d = docx.Document()
    st = d.styles["Normal"]; st.font.size = Pt(12); st.font.name = "Nirmala UI"
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(attr), "Nirmala UI")
    w_mm, h_mm = {"A4": (210, 297), "legal": (216, 356), "letter": (216, 279)}[paper]
    sec = d.sections[0]; sec.page_width, sec.page_height = Mm(w_mm), Mm(h_mm)
    strip = lambda t: re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    if watermark:
        p = d.add_paragraph("খসড়া / DRAFT: চূড়ান্ত করার আগে দলিল লেখক বা আইনজীবী দ্বারা যাচাই করুন")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for kind, val in blocks:
        if kind in ("h1", "h2", "h3"):
            h = d.add_heading(strip(val), level=int(kind[1]))
            if kind == "h1":
                h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif kind == "p":
            p = d.add_paragraph()
            for part in re.split(r"(\*\*.+?\*\*)", val.replace("`", "")):
                if part.startswith("**"):
                    p.add_run(part[2:-2]).bold = True
                else:
                    p.add_run(part)
        elif kind == "note":
            continue  # drafter's notes are not printed, as in the HTML
        elif kind == "hr":
            d.add_paragraph("―" * 20)
        elif kind == "table" and val:
            t = d.add_table(rows=len(val), cols=max(len(r) for r in val))
            t.style = "Table Grid"
            for r, row in enumerate(val):
                for c, cell in enumerate(row):
                    t.cell(r, c).text = strip(cell)
                    if r == 0:
                        for run in t.cell(r, c).paragraphs[0].runs:
                            run.bold = True
        elif kind in ("ul", "ol"):
            for n, text in val:
                d.add_paragraph((n + " " if kind == "ol" else "• ") + strip(text))
    if footer:
        d.add_paragraph(footer)
    d.save(path)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--out")
    ap.add_argument("--title")
    ap.add_argument("--paper", default="A4", choices=["A4", "legal", "letter"])
    ap.add_argument("--docx", action="store_true")
    ap.add_argument("--pdf", action="store_true",
                    help="also write a PDF (needs Chrome/Chromium/Edge, WeasyPrint "
                    "or LibreOffice on the machine)")
    ap.add_argument("--no-watermark", action="store_true",
                    help="only for papers that are not deeds (applications, receipts, sheets)")
    ap.add_argument("--footer", default="খসড়া: jomi-joma সহায়ক দ্বারা প্রস্তুত। "
                    "আইনগত পরামর্শ নয়; স্বাক্ষর বা রেজিস্ট্রির আগে লাইসেন্সধারী দলিল লেখক বা আইনজীবী দ্বারা যাচাই করুন।")
    a = ap.parse_args()
    try:
        with open(a.draft, encoding="utf-8") as fh:
            lines = fh.readlines()
    except (OSError, UnicodeDecodeError) as e:
        sys.exit(f"Input problem: cannot read {a.draft}: {e}")
    if not "".join(lines).strip():
        sys.exit(f"Input problem: {a.draft} is empty.")
    blocks = to_blocks(lines)
    title = a.title or next((v for k, v in blocks if k == "h1"), "Draft")
    out = a.out or os.path.splitext(a.draft)[0] + ".html"
    footer = "" if a.no_watermark and a.footer.startswith("খসড়া") else a.footer
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(to_html(blocks, title, a.paper, not a.no_watermark, footer))
    print(f"Wrote {out}")
    if a.pdf:
        import importlib.util
        pspec = importlib.util.spec_from_file_location(
            "pdf_out", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pdf_out.py"))
        pdf_out = importlib.util.module_from_spec(pspec)
        pspec.loader.exec_module(pdf_out)
        pdf_out.report(out)
    text = "".join(ln for ln in lines if not ln.lstrip().startswith(">"))
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    ph = PLACEHOLDER.findall(text)
    br = BRACKET_BLANK.findall(text)
    if ph or br:
        labels = list(dict.fromkeys(x.strip() for x in ph + br if x.strip()))
        print(f"STILL NEEDED: {len(ph) + len(br)} blanks in all "
              f"({len(ph)} {{{{placeholder}}}}, {len(br)} [____ : ...]); "
              f"{len(labels)} distinct labels follow, and a label that repeats "
              "(mother's name, NID) is needed once for each party.")
        for lab in labels[:60]:
            print("  -", lab)
        unnamed = sum(1 for x in ph + br if not x.strip())
        if unnamed:
            print(f"  - plus {unnamed} unnamed blank(s) (table cells, khatian "
                  "and boundary fields)")
        if len(labels) > 60:
            print(f"  ... and {len(labels) - 60} more")
    if a.docx:
        dp = os.path.splitext(out)[0] + ".docx"
        if to_docx(blocks, dp, title, not a.no_watermark, footer, a.paper):
            print(f"Wrote {dp}")
        else:
            print("python-docx is not installed, so no .docx was written "
                  "(pip install python-docx), or open the HTML in Word.")


if __name__ == "__main__":
    main()
