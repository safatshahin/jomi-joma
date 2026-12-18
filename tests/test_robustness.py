"""Robustness checks: random families, every note has Bengali wording, and bad
input ends with a clear message instead of a traceback.

    python3 tests/test_robustness.py
"""
import ast
import importlib.util
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from fractions import Fraction as F

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "skills", "jomi-joma", "scripts")
spec = importlib.util.spec_from_file_location("inh", os.path.join(S, "inheritance.py"))
inh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inh)

fails = 0


def ok(name, cond, detail=""):
    global fails
    print(("PASS  " if cond else "FAIL  ") + name + ("" if cond else "  " + str(detail)))
    fails += 0 if cond else 1


RELS = {
    "muslim": ["husband", "wife", "father", "mother", "son", "daughter",
               "paternal_grandfather", "maternal_grandmother",
               "paternal_grandmother", "full_brother", "full_sister",
               "consanguine_brother", "consanguine_sister", "uterine_brother",
               "uterine_sister", "full_brothers_son", "full_paternal_uncle"],
    "shia": ["husband", "wife", "father", "mother", "son", "daughter",
             "full_brother", "full_sister", "consanguine_brother",
             "consanguine_sister", "uterine_brother", "uterine_sister"],
    "christian": ["husband", "wife", "father", "mother", "son", "daughter",
                  "full_brother", "full_sister"],
    "hindu": ["wife", "son", "daughter", "daughter_unmarried", "daughter_married",
              "daughter_sonless", "daughters_son", "father", "mother",
              "full_brother", "consanguine_brother", "full_brothers_son"],
}
BENGALI = re.compile("[\u0980-\u09ff]")


def family(rng, law, depth=0):
    out, n = [], 0
    for rel in rng.sample(RELS[law], rng.randint(1, 5)):
        many = rel in ("son", "daughter", "full_brother", "full_sister", "wife")
        for _ in range(rng.randint(1, 3) if many and rel != "wife" else 1):
            n += 1
            h = {"name": f"P{depth}_{rng.randrange(10**6)}_{n}", "relation": rel}
            if rel in ("son", "daughter") and depth < 2 and rng.random() < 0.35:
                h["status"] = rng.choice(["died_after", "died_before"])
                if rng.random() < 0.9:
                    h["heirs"] = family(rng, law, depth + 1)
            out.append(h)
    return out


rng = random.Random(20261217)
seen_notes, bad_sum, crashes, runs, refused = set(), [], [], 0, 0
for i in range(4000):
    law = rng.choice(list(RELS))
    data = {"law": law, "heirs": family(rng, law)}
    try:
        _, totals, _, notes = inh.compute(data)
    except inh.InputError:
        refused += 1
        continue
    except Exception as e:                      # noqa: BLE001
        crashes.append((law, repr(e), json.dumps(data)[:300]))
        continue
    runs += 1
    if sum(totals.values(), F(0)) != 1 or any(v < 0 for v in totals.values()):
        bad_sum.append((law, json.dumps(data)[:300]))
    seen_notes.update(notes)

ok(f"random families: no crash ({runs} computed, {refused} refused with a message)",
   not crashes, crashes[:2])
ok("random families: shares always add up to exactly 1 and none is negative",
   not bad_sum, bad_sum[:2])
untranslated = [n for n in seen_notes
                if inh.note_bn(n) == n or not BENGALI.search(inh.note_bn(n))]
ok(f"every note produced has Bengali wording ({len(seen_notes)} distinct notes)",
   not untranslated, untranslated[:3])

# every note literal in the source is covered by the Bengali table
src = open(os.path.join(S, "inheritance.py"), encoding="utf-8").read()
tree = ast.parse(src)
consts = {"caution": inh.HINDU_CAUTION, "LIMITED": inh.HINDU_LIMITED,
          "SHIA_CAUTION": inh.SHIA_CAUTION}


def render(node):
    """Evaluate a note expression with sample values for its variables."""
    if isinstance(node, ast.Constant):
        return [str(node.value)]
    if isinstance(node, ast.Name):
        return [consts.get(node.id, "X")]
    if isinstance(node, ast.JoinedStr):
        parts = [""]
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts = [p + v.value for p in parts]
            else:
                seg = ast.get_source_segment(src, v.value)
                val = ("1/2" if seg in ("total", "residue", "rem", "weight") else
                       "son" if seg == "rel" else
                       "father" if seg in ("label", "label2") else
                       "Owner" if seg == "owner_label" else
                       "{msg}" if seg == "msg" else "Rahim")
                parts = [p + val for p in parts]
        return parts
    if isinstance(node, ast.BinOp):
        return [a + b for a in render(node.left) for b in render(node.right)]
    if isinstance(node, ast.IfExp):
        return render(node.body) + render(node.orelse)
    return ["?"]


missing = []
for n in ast.walk(tree):
    if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == "append"
            and getattr(n.func.value, "id", "") in ("notes", "local")):
        for text in render(n.args[0]):
            if "{msg}" in text:
                continue
            try:
                inh.note_bn(text, strict=True)
            except KeyError:
                missing.append(text[:90])
ok("every note written in the calculator has an entry in the Bengali table",
   not missing, missing[:3])


def run(script, *args, stdin=None):
    p = subprocess.run([sys.executable, os.path.join(S, script), *args],
                       capture_output=True, text=True, input=stdin)
    return p.returncode, p.stdout + p.stderr


tmp = tempfile.mkdtemp()


def jf(name, obj):
    path = os.path.join(tmp, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False))
    return path


bad = [
    ("inheritance.py", [os.path.join(tmp, "missing.json")]),
    ("inheritance.py", [jf("broken.json", "{not json")]),
    ("inheritance.py", [jf("list.json", [1, 2])]),
    ("inheritance.py", [jf("norel.json", {"heirs": [{"name": "A"}]})]),
    ("inheritance.py", [jf("badrel.json", {"heirs": [{"name": "A", "relation": "neighbour"}]})]),
    ("inheritance.py", [jf("badstatus.json", {"heirs": [{"name": "A", "relation": "son", "status": "gone"}]})]),
    ("inheritance.py", [jf("empty.json", {"heirs": []})]),
    ("inheritance.py", [jf("heirsstr.json", {"heirs": "son"})]),
    ("inheritance.py", [jf("area.json", {"estate": {"area_decimals": "abc"}, "heirs": [{"name": "A", "relation": "son"}]})]),
    ("inheritance.py", ["--quick", "son=x"]),
    ("inheritance.py", ["--quick", "son=2", "--area", "ten"]),
    ("inheritance.py", ["--quick", "husband,wife"]),
    ("inheritance.py", ["--quick", "son=0"]),
    ("farayez_sheet.py", [os.path.join(tmp, "missing.json")]),
    ("farayez_sheet.py", [jf("broken2.json", "[")]),
    ("farayez_sheet.py", [jf("plots.json", {"estate": {"plots": [{"dag": "1"}]}, "heirs": [{"name": "A", "relation": "son"}]}), "--out", os.path.join(tmp, "x")]),
    ("farayez_sheet.py", [jf("rate.json", {"heirs": [{"name": "A", "relation": "son"}]}), "--rate", "lots", "--out", os.path.join(tmp, "y")]),
    ("land_calc.py", ["convert", "ten", "decimal", "katha"]),
    ("land_calc.py", ["convert", "10", "furlong", "katha"]),
    ("land_calc.py", ["share", "1/0", "33"]),
    ("land_calc.py", ["deadline", "31/02/2026", "30"]),
    ("land_calc.py", ["bndate", "yesterday"]),
    ("land_calc.py", ["words", "minus five"]),
    ("land_calc.py", ["price", "abc", "800000"]),
    ("land_calc.py", ["preempt", "--price", "x", "--deed-date", "2026-01-01"]),
    ("land_calc.py", ["ana", "17"]),
    ("render_document.py", [os.path.join(tmp, "missing.md")]),
    ("render_document.py", [jf("empty.md", "")]),
    ("inheritance.py", ["--quick", "wife,son", "--total-price", "1e400"]),
    ("inheritance.py", [jf("twins.json", {"heirs": [{"name": "A", "relation": "son"}, {"name": "A", "relation": "daughter"}]})]),
    ("inheritance.py", [jf("ghost.json", {"propositus": "Dada", "heirs": [{"name": "K", "relation": "son", "status": "died_after", "heirs": [{"name": "Dada", "relation": "father"}, {"name": "R", "relation": "son"}]}]})]),
    ("farayez_sheet.py", [jf("ok.json", {"heirs": [{"name": "A", "relation": "son"}]}), "--out", os.path.join(tmp, "no", "such", "dir", "x")]),
    ("land_calc.py", ["convert", "1e999", "acre"]),
    ("land_calc.py", ["convert", "-5", "decimal"]),
    ("land_calc.py", ["convert", "5", "decimal", "--define", "kani=0"]),
    ("land_calc.py", ["words", "-5"]),
    ("land_calc.py", ["words", "1e30"]),
    ("land_calc.py", ["deadline", "2026-12-20", "-99999999"]),
    ("land_calc.py", ["bndate", "0001-01-01"]),
    ("land_calc.py", ["share", "33", "--fraction", "7/3"]),
    ("land_calc.py", ["regcost", "--value", "5000000"]),
    ("land_calc.py", ["regcost", "--value", "5000000", "--stamp", "150"]),
    ("land_calc.py", ["regcost", "--value", "5000000", "--fixed", "-10"]),
]
for script, args in bad:
    code, text = run(script, *args)
    ok(f"bad input gives a message, not a traceback: {script} {' '.join(os.path.basename(a) for a in args)[:48]}",
       "Traceback" not in text and (code != 0 or "WARNING" in text or "Input problem" in text),
       text.strip()[-200:])

# Unicode names, both languages, name maps
fam = {"law": "muslim", "propositus": "আব্দুল করিম",
       "estate": {"plots": [{"khatian": "১২", "dag": "৩৪", "area_decimals": 33}]},
       "names_en": {"আব্দুল করিম": "Abdul Karim", "রহিম": "Rahim", "হাসিনা": "Hasina"},
       "heirs": [{"name": "রহিম", "relation": "son"},
                 {"name": "হাসিনা", "relation": "daughter"},
                 {"name": "জামাল", "relation": "son", "status": "died_before",
                  "heirs": [{"name": "রাফি", "relation": "son"}]}]}
code, text = run("farayez_sheet.py", jf("uni.json", fam), "--lang", "both",
                 "--out", os.path.join(tmp, "uni"), "--csv")
bn = open(os.path.join(tmp, "uni-bn.html"), encoding="utf-8").read() if code == 0 else ""
en = open(os.path.join(tmp, "uni-en.html"), encoding="utf-8").read() if code == 0 else ""
ok("both-language sheets are written in one run", code == 0 and bn and en, text[-200:])
ok("Bengali sheet: notes are in Bengali",
   "মুসলিম পারিবারিক আইন অধ্যাদেশ ১৯৬১ এর ৪ ধারা অনুযায়ী" in bn and "under MFLO" not in bn)
ok("English sheet: notes are in English and mapped names are used",
   "under MFLO 1961 s.4" in en and "Rahim" in en and "Abdul Karim" in en
   and "রহিম" not in en)

good = [
    (["convert", "16.5", "decimals"], "10 katha"),
    (["convert", "১৬.৫", "শতাংশ"], "7,187.4 sqft"),
    (["preempt", "--price", "18 lakh", "--registration-date", "2026-11-02",
      "--filing-date", "2027-01-05", "--knowledge-date", "2026-12-10"], "22,75,250"),
    (["preempt", "--price", "18,00,000", "--deed-date", "2026-11-02"], "Friday"),
    (["regcost", "--value", "50 lakh", "--stamp", "1.5", "--regfee", "1", "--local", "2"], "2,25,000"),
]
for args, want in good:
    code, text = run("land_calc.py", *args)
    ok(f"friendly input accepted: land_calc.py {' '.join(args)[:50]}",
       code == 0 and want in text, text[-200:])
code, text = run("land_calc.py", "preempt", "--price", "500000", "--law", "nat")
ok("NAT pre-emption does not print the SAT homestead remark", "s.96" not in text.split("s.24")[-1])
sale = {"law": "muslim", "estate": {"area_decimals": "4.82"}, "not_selling": ["S5", "D2", "D3"],
        "heirs": [{"name": f"S{i}", "relation": "son"} for i in range(1, 6)]
                 + [{"name": f"D{i}", "relation": "daughter"} for i in range(1, 4)]}
code, text = run("farayez_sheet.py", jf("sale.json", sale), "--lang", "en", "--sale-total",
                 "2669520", "--advance", "800000", "--sign", "sellers",
                 "--out", os.path.join(tmp, "sale"))
sh = open(os.path.join(tmp, "sale.html"), encoding="utf-8").read() if code == 0 else ""
sig = sh.split("<h2>Signature</h2>")[-1]
ok("sale money: columns add up exactly to the price, advance and balance",
   all(x in sh for x in (">26,69,520<", ">8,00,000<", ">18,69,520<", ">5,93,227<")), text[-200:])
ok("signature block lists sellers only", "S1" in sig and "S5" not in sig and "D2" not in sig)
code, text = run("farayez_sheet.py", jf("sale.json", sale), "--lang", "en", "--sale-total",
                 "2669520", "--sign", "none", "--out", os.path.join(tmp, "sale2"))
sh = open(os.path.join(tmp, "sale2.html"), encoding="utf-8").read() if code == 0 else ""
ok("price only, no signature block: one money column and no signature table",
   ">26,69,520<" in sh and "Due from the advance" not in sh and "<h2>Signature</h2>" not in sh,
   text[-200:])
try:
    import openpyxl
except ImportError:
    openpyxl = None
if openpyxl:
    code, text = run("farayez_sheet.py", jf("sale.json", sale), "--lang", "bn", "--sale-total",
                     "2669520", "--sign", "none", "--xlsx", "--out", os.path.join(tmp, "sale3"))
    ws = openpyxl.load_workbook(os.path.join(tmp, "sale3.xlsx")).active
    vals = [c.value for r in ws.iter_rows() for c in r if c.value is not None]
    ok("Excel sheet is complete: plots or area, shares, sellers' money, assumptions; land and totals are formulas",
       code == 0 and "বিক্রয়ে অংশগ্রহণকারী" in vals and 593227 in vals
       and any(str(v).startswith("=SUM(") for v in vals)
       and any(str(v).startswith("=E") for v in vals) and "স্বাক্ষর" not in vals, text[-200:])
code, text = run("farayez_sheet.py", jf("sale.json", sale), "--lang", "bn", "--pdf",
                 "--out", os.path.join(tmp, "pdfcheck"))
pdf = os.path.join(tmp, "pdfcheck.pdf")
if "No PDF written" in text:
    ok("PDF: no engine on this machine, and the script says so plainly", code == 0)
else:
    ok("PDF is written, with a Bengali font in it or a plain warning that there is none",
       code == 0 and os.path.exists(pdf) and open(pdf, "rb").read(5) == b"%PDF-"
       and (b"Bengali" in open(pdf, "rb").read() or b"FreeS" in open(pdf, "rb").read()
            or "WARNING: the page has Bengali text" in text), text[-300:])
two = dict(sale, estate={"plots": [{"khatian": "1", "dag": "327", "area_decimals": "0.34"},
                                   {"khatian": "1", "dag": "328", "area_decimals": "4.48"}]})
code, text = run("farayez_sheet.py", jf("two.json", two), "--lang", "en", "--by-plot",
                 "--xlsx", "--out", os.path.join(tmp, "two"))
sh = open(os.path.join(tmp, "two.html"), encoding="utf-8").read() if code == 0 else ""
ok("land shown dag by dag: a column per plot plus the total (2/13 of 0.34, 4.48 and 4.82)",
   "Dag 327 (decimals)" in sh and "Dag 328 (decimals)" in sh
   and ">0.0523<" in sh and ">0.6892<" in sh and ">0.7415<" in sh, text[-200:])
if openpyxl and code == 0:
    ws = openpyxl.load_workbook(os.path.join(tmp, "two.xlsx")).active
    vals = [str(c.value) for r in ws.iter_rows() for c in r if c.value is not None]
    ok("Excel: per-dag land columns are formulas pointing at each plot's area",
       "Dag 327 (decimals)" in vals and any(v.endswith("*$D$7") for v in vals)
       and any(v.endswith("*$D$8") for v in vals), [v for v in vals if "$D$" in v][:4])
code, text = run("farayez_sheet.py", jf("sale.json", sale), "--lang", "en", "--sale-total",
                 "2669520", "--deduct", "Expenses=450000", "--deduct", "Reserve=350000",
                 "--out", os.path.join(tmp, "ded"))
sh = open(os.path.join(tmp, "ded.html"), encoding="utf-8").read() if code == 0 else ""
ok("expenses are deducted before dividing: gross, deduction and net columns add up exactly",
   all(x in sh for x in (">26,69,520<", ">8,00,000<", ">18,69,520<", ">4,15,449<", "Reserve")),
   text[-200:])
code, text = run("farayez_sheet.py", jf("sale.json", sale), "--sale-total", "1000",
                 "--deduct", "Too much=2000", "--out", os.path.join(tmp, "ded2"))
ok("deductions larger than the price are refused with a message",
   code != 0 and "Traceback" not in text and "more than the sale total" in text, text[-200:])
code, text = run("farayez_sheet.py", jf("sale.json", sale), "--lang", "en", "--sale-total",
                 "2669520", "--deduct", "Costs=225000", "--deduct", "Registry=165000",
                 "--deduct", "Reserve=350000", "--deduct-columns",
                 "--out", os.path.join(tmp, "ded3"))
sh = open(os.path.join(tmp, "ded3.html"), encoding="utf-8").read() if code == 0 else ""
ok("each expense in its own column, every column adding up exactly",
   all(x in sh for x in ("Costs (taka)", "Registry (taka)", "Reserve (taka)", ">2,25,000<",
                         ">1,65,000<", ">3,50,000<", ">19,29,520<", ">50,000<", ">4,28,782<"))
   and "A4 landscape" in sh, text[-200:])
r = inh.rnd(F(33, 32), 4)
ok("areas round half-up (1.03125 -> 1.0313)", r == 1.0313, r)

print(f"\n{fails} failure(s)")
sys.exit(1 if fails else 0)
