#!/usr/bin/env python3
"""Checks for the calculators. Run: python3 tests/test_scripts.py"""
import json
import os
import subprocess
import sys
sys.dont_write_bytecode = True
import tempfile
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "skills", "jomi-joma", "scripts")
INH = os.path.join(S, "inheritance.py")
CALC = os.path.join(S, "land_calc.py")
fails = 0


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True)


def shares(quick=None, data=None, law=None):
    args = [INH, "--json"]
    if law:
        args += ["--law", law]
    if quick:
        args += ["--quick", quick]
    else:
        fh = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                         encoding="utf-8")
        json.dump(data, fh)
        fh.close()
        args.append(fh.name)
    out = run(*args)
    assert out.returncode == 0, out.stderr
    res = json.loads(out.stdout)
    assert res["sum"] == "1/1", res
    return {h["name"]: F(h["fraction"]) for h in res["heirs"]}


def check(name, got, want):
    global fails
    want = {k: F(v) for k, v in want.items()}
    ok = all(got.get(k) == v for k, v in want.items())
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails += 1
        print("   want", want, "\n   got ", got)


# Classical Hanafi cases
check("wife, 2 sons, 3 daughters",
      shares("wife,son=2,daughter=3"),
      {"wife": "1/8", "son 1": "1/4", "daughter 1": "1/8"})
check("husband, mother, 2 full sisters (awl to 8)",
      shares("husband,mother,full_sister=2"),
      {"husband": "3/8", "mother": "1/8", "full_sister 1": "1/4"})
check("husband, daughter, father, mother (awl to 13)",
      shares("husband,daughter,father,mother"),
      {"husband": "3/13", "daughter": "6/13", "father": "2/13", "mother": "2/13"})
check("wife, father, mother (mother 1/3 of remainder)",
      shares("wife,father,mother"),
      {"wife": "1/4", "mother": "1/4", "father": "1/2"})
check("husband, father, mother",
      shares("husband,father,mother"),
      {"husband": "1/2", "mother": "1/6", "father": "1/3"})
check("2 daughters, mother (radd)",
      shares("daughter=2,mother"),
      {"daughter 1": "2/5", "mother": "1/5"})
check("wife, daughter, full sister (sister residuary)",
      shares("wife,daughter,full_sister"),
      {"wife": "1/8", "daughter": "1/2", "full_sister": "3/8"})
check("wife, 2 daughters, paternal uncle",
      shares("wife,daughter=2,full_paternal_uncle"),
      {"wife": "1/8", "daughter 1": "1/3", "full_paternal_uncle": "5/24"})
check("father and daughter",
      shares("father,daughter"), {"father": "1/2", "daughter": "1/2"})
check("son excludes brother",
      shares("son,full_brother,wife"),
      {"son": "7/8", "wife": "1/8", "full_brother (excluded, no share)": "0"})
check("father excludes brothers but they reduce mother",
      shares("father,mother,full_brother=2"),
      {"mother": "1/6", "father": "5/6", "full_brother 1 (excluded, no share)": "0"})
check("one daughter, wife, no other heir (radd to daughter only)",
      shares("wife,daughter"), {"wife": "1/8", "daughter": "7/8"})
check("sole wife takes all",
      shares("wife"), {"wife": "1"})
check("uterine siblings share 1/3 equally",
      shares("husband,mother,uterine_brother,uterine_sister"),
      {"husband": "1/2", "mother": "1/6", "uterine_brother": "1/6",
       "uterine_sister": "1/6"})
check("full sister + consanguine sister complete 2/3",
      shares("full_sister,consanguine_sister,full_paternal_uncle"),
      {"full_sister": "1/2", "consanguine_sister": "1/6",
       "full_paternal_uncle": "1/3"})
check("grandmother takes 1/6 when mother is dead",
      shares("maternal_grandmother,son"),
      {"maternal_grandmother": "1/6", "son": "5/6"})
check("5 sons, 3 daughters",
      shares("son=5,daughter=3"), {"son 1": "2/13", "daughter 1": "1/13"})

# MFLO s.4 and successive deaths
fam = {"law": "muslim", "heirs": [
    {"name": "Son", "relation": "son"},
    {"name": "Daughter", "relation": "daughter"},
    {"name": "Father", "relation": "father"},
    {"name": "Dead son", "relation": "son", "status": "died_before",
     "heirs": [{"name": "Widow", "relation": "wife"},
               {"name": "SS", "relation": "son"},
               {"name": "SD", "relation": "daughter"}]}]}
check("predeceased son represented by his children only",
      shares(data=fam),
      {"Son": "1/3", "Daughter": "1/6", "Father": "1/6", "SS": "2/9", "SD": "1/9"})

with open(os.path.join(ROOT, "skills", "jomi-joma", "assets",
                       "family-example.json"), encoding="utf-8") as fh:
    ex = json.load(fh)
check("example family (successive deaths)",
      shares(data=ex),
      {"Son A": "2/13", "B grandson 1": "2/39", "B granddaughter 1": "1/39",
       "C widow": "1/52", "C son": "7/78", "C daughter": "7/156",
       "F husband": "1/52", "F son 1": "3/104", "Daughter G": "1/13"})

fam2 = {"law": "muslim", "heirs": [
    {"name": "Mother", "relation": "wife"},
    {"name": "A", "relation": "son"},
    {"name": "B", "relation": "son", "status": "died_after",
     "heirs": [{"name": "Mother", "relation": "mother"},
               {"name": "B wife", "relation": "wife"},
               {"name": "B daughter", "relation": "daughter"},
               {"name": "A", "relation": "full_brother"}]}]}
# Owner: wife 1/8, sons 7/16 each. B's 7/16: mother 1/6, wife 1/8, daughter 1/2,
# brother residue 5/24.
check("same person inheriting by two routes is totalled",
      shares(data=fam2),
      {"Mother": F(1, 8) + F(7, 16) * F(1, 6),
       "A": F(7, 16) + F(7, 16) * F(5, 24),
       "B wife": F(7, 16) * F(1, 8), "B daughter": F(7, 16) * F(1, 2)})

check("christian: widow and three children",
      shares("wife,son,daughter=2", law="christian"),
      {"wife": "1/3", "son": "2/9", "daughter 1": "2/9"})

# land_calc
def out(*a):
    r = run(CALC, *a)
    assert r.returncode == 0, r.stderr
    return r.stdout


def expect(name, text, *needles):
    global fails
    ok = all(n in text for n in needles)
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails += 1
        print(text)


expect("58 decimals conversions", out("convert", "58", "decimal"),
       "0.58 acre", "25,264.8 sqft", "35.1515 katha")
expect("1 bigha = 33 decimals", out("convert", "1", "bigha", "--to", "decimal"),
       "33 decimal")
expect("1 katha = 720 sqft", out("convert", "1", "katha", "--to", "sqft"),
       "718.74")  # 1.65 dec x 435.6; the 720 figure is the nominal value
expect("one third of 114", out("share", "114", "--fraction", "1/3"),
       "= 38 decimals")
expect("bayna arithmetic", out("price", "--area", "3.3369", "--rate", "800000",
                                "--paid", "800000", "--stated-total", "2669520"),
       "2,669,520", "MATCHES", "1,869,520", "29.97%")
expect("deadline", out("deadline", "2026-12-20", "120"), "19 April 2027")
expect("ana notation", out("ana", "--ana", "8"), "1/2 of the whole")
expect("sum check", out("sum", "0.340", "4.480", "--expect", "4.82"), "Matches")

check("shia: daughter and both parents (radd)",
      shares("daughter,father,mother", law="shia"),
      {"daughter": "3/5", "father": "1/5", "mother": "1/5"})
check("shia: no awl, shortfall falls on daughters",
      shares("husband,father,mother,daughter=2", law="shia"),
      {"husband": "1/4", "father": "1/6", "mother": "1/6", "daughter 1": "5/24"})
check("shia: daughter excludes brother",
      shares("wife,daughter,full_brother", law="shia"),
      {"wife": "1/8", "daughter": "7/8"})
check("shia: mother reduced by brothers when father alive",
      shares("husband,mother,father,full_brother=2", law="shia"),
      {"husband": "1/2", "mother": "1/6", "father": "1/3"})
check("shia: class II, shortfall on full sister",
      shares("husband,full_sister,uterine_brother", law="shia"),
      {"husband": "1/2", "full_sister": "1/3", "uterine_brother": "1/6"})
hfam = {"law": "hindu", "heirs": [
    {"name": "Son 1", "relation": "son"},
    {"name": "Widow", "relation": "wife"},
    {"name": "Dead son A", "relation": "son", "status": "died_before",
     "heirs": [{"name": "A widow", "relation": "wife"}]},
    {"name": "Dead son B", "relation": "son", "status": "died_before",
     "heirs": [{"name": "B widow", "relation": "wife"},
               {"name": "B son", "relation": "son"}]},
    {"name": "Daughter", "relation": "daughter"}]}
check("hindu: 1937 Act widows and predeceased sons' branches",
      shares(data=hfam),
      {"Son 1": "1/4", "Widow [limited estate]": "1/4",
       "A widow [limited estate]": "1/4", "B widow [limited estate]": "1/8",
       "B son": "1/8"})
check("hindu: unmarried daughter before married",
      shares("daughter_unmarried,daughter_married=2,full_brother", law="hindu"),
      {"daughter_unmarried [limited estate]": "1"})
check("hindu: father before brothers",
      shares("father,full_brother=2", law="hindu"), {"father": "1"})
check("hindu outline: widow and two sons share equally",
      shares("wife,son=2,daughter", law="hindu"),
      {"wife [limited estate]": "1/3", "son 1": "1/3"})
expect("pre-emption deposit", out("preempt", "--price", "1000000", "--deed-date",
       "2026-06-17", "--filing-date", "2026-12-17"), "2,50,000", "12,90,110")
expect("registration cost", out("regcost", "--value", "2000000", "--stamp", "1.5",
       "--regfee", "1", "--local", "3", "--source", "3"), "1,70,000")

expect("bengali words and money", out("words", "2669520"),
       "২৬,৬৯,৫২০", "ছাব্বিশ লক্ষ ঊনসত্তর হাজার পাঁচশত বিশ")
expect("bangla date: 21 Feb = 8 Falgun", out("bndate", "2026-02-21"), "৮ ফাল্গুন ১৪৩২")
expect("bangla date: 14 Apr = 1 Boishakh", out("bndate", "2026-04-14"), "১ বৈশাখ ১৪৩৩")
expect("bangla date: 16 Dec = 1 Poush", out("bndate", "2026-12-16"), "১ পৌষ ১৪৩৩")
expect("deadline by months", out("deadline", "2026-12-16", "--months", "2"),
       "16 February 2027")
expect("deadline flags weekend", out("deadline", "2026-12-20", "90"),
       "weekly holiday", "Thursday 18 March 2027")
expect("pre-emption last date", out("preempt", "--price", "1200000", "--deed-date",
       "2026-11-09", "--filing-date", "2026-12-17", "--knowledge-date", "2026-12-16"),
       "15,09,995", "16 February 2027", "09 November 2029")
reg = {"law": "muslim", "heirs": [
    {"name": "Dadi", "relation": "wife", "status": "died_after", "heirs": [
        {"name": "Rahim", "relation": "son"}, {"name": "Jamal", "relation": "son"},
        {"name": "Hasina", "relation": "daughter"}, {"name": "Rokeya", "relation": "daughter"},
        {"name": "Karim", "relation": "son", "status": "died_before", "heirs": [
            {"name": "Rafi", "relation": "son"}, {"name": "Mitu", "relation": "daughter"}]}]},
    {"name": "Karim", "relation": "son", "status": "died_after", "heirs": [
        {"name": "Salma", "relation": "wife"},
        {"name": "Dadi", "relation": "mother", "status": "died_after"},
        {"name": "Rafi", "relation": "son"}, {"name": "Mitu", "relation": "daughter"}]},
    {"name": "Rahim", "relation": "son"}, {"name": "Jamal", "relation": "son"},
    {"name": "Hasina", "relation": "daughter"}, {"name": "Rokeya", "relation": "daughter"}]}
check("widow who also inherits from a son: heirs written once",
      shares(data=reg),
      {"Rahim": "199/768", "Hasina": "199/1536", "Rafi": "25/192",
       "Mitu": "25/384", "Salma": "7/256"})

# document tools
tmp = tempfile.mkdtemp()
fam = os.path.join(ROOT, "skills", "jomi-joma", "assets", "family-example.json")
r = run(os.path.join(S, "farayez_sheet.py"), fam, "--out", os.path.join(tmp, "f"), "--csv")
sheet = open(os.path.join(tmp, "f.html"), encoding="utf-8").read() if r.returncode == 0 else r.stderr
expect("farayez sheet (Bengali)", sheet, "ফারায়েজ", "২/১৩", "৭/১৫৬", "০.৭৪১৫", "সর্বমোট")
r = run(os.path.join(S, "farayez_sheet.py"), fam, "--out", os.path.join(tmp, "e"),
        "--lang", "en", "--not-selling", "Son E,Daughter G,Daughter H")
sheet = open(os.path.join(tmp, "e.html"), encoding="utf-8").read() if r.returncode == 0 else r.stderr
expect("farayez sheet (English, sellers split)", sheet, "Not taking part in the sale",
       "9/13", "3.3369")
tdir = os.path.join(ROOT, "skills", "jomi-joma", "assets", "templates")
bad = []
for name in sorted(os.listdir(tdir)):
    r = run(os.path.join(S, "render_document.py"), os.path.join(tdir, name),
            "--out", os.path.join(tmp, name + ".html"))
    if r.returncode != 0 or "<h1>" not in open(os.path.join(tmp, name + ".html"),
                                               encoding="utf-8").read():
        bad.append(name)
expect("all %d templates render" % len(os.listdir(tdir)), "ok" if not bad else str(bad), "ok")

print("\n%d failure(s)" % fails)
sys.exit(1 if fails else 0)
