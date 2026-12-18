"""Make a printable farayez (ফারায়েজ) sheet from a family file.

  farayez_sheet.py family.json                      -> family-farayez.html
  farayez_sheet.py family.json --xlsx               -> also .xlsx (needs openpyxl)
  farayez_sheet.py family.json --csv --lang en
  farayez_sheet.py family.json --not-selling "Name A,Name B" --rate 800000

The family file is the same one inheritance.py reads. Extra optional keys:

  "estate": {
     "label": "...", "district": "...", "upazila": "...", "mouza": "...",
     "jl_no": "...",
     "plots": [{"khatian": "RS 120", "dag": "215", "area_decimals": 33}],
     "price_per_decimal": 800000
  },
  "propositus": "name of the owner who died",
  "propositus_died": "2001-05-12",
  "not_selling": ["names of heirs not taking part in a sale"],
  "prepared_by": "...", "notes": ["free text lines"]

Calculation notes are printed in the sheet's language (--lang bn or en).
Family-specific lines go under "notes"; give "notes_bn" and "notes_en" instead
when both language versions of the sheet are wanted. --lang both writes the
two sheets in one run. For a sale, --sale-total and --advance (or
"sale_total" / "sale_advance" under "estate") add each seller's money, and
--sign sellers (or "sign": "sellers") leaves non-sellers off the signature
block; --sign none leaves the block out. --by-plot (or "by_plot": true) adds a
land column for every dag, so each heir's share of each plot is shown.
--deduct "Broker's commission=60000" (repeatable, or "sale_deductions" under
"estate") takes expenses out of the sale total before it is divided, and
--deduct-columns (or "sale_deduction_columns": true) gives each expense its
own column. A wide sheet prints in landscape. Names print as written in the family file; to show them
in the other script add a map, e.g. "names_en": {"রহিম": "Rahim"} (or
"names_bn"), which is applied to every name, the owner and the place names.

The sheet shows the plots, each branch of the family with its members'
fractions, percentages, decimals of land and (if a rate is given) money,
then a consolidated list, the assumptions the calculation rests on, and
signature lines. It is a working paper for the family, not a deed.
"""
import argparse
import csv
import datetime
import html
import importlib.util
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("inheritance",
                                              os.path.join(HERE, "inheritance.py"))
inh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inh)

BN_DIG = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
EN_DIG = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def digits(text, lang):
    """Record numbers (khatian, dag, dates) in the sheet's own digits."""
    return str(text).translate(BN_DIG if lang == "bn" else EN_DIG)
REL_BN = inh.REL_BN
T = {
    "bn": dict(title="ফারায়েজ / ওয়ারিশদের অংশের হিসাব", owner="মূল মালিক (মৃত)",
               died="মৃত্যুর তারিখ", law="প্রযোজ্য আইন", plots="সম্পত্তির বিবরণ",
               khatian="খতিয়ান", dag="দাগ নং", area="পরিমাণ (শতাংশ)", total="মোট",
               sl="ক্রমিক", name="নাম", rel="সম্পর্ক", frac="অংশ", pct="শতকরা",
               dec="জমি (শতাংশ)", dec_total="মোট জমি (শতাংশ)", taka="টাকা", branch="শাখা", shares="ওয়ারিশদের অংশ (শাখা অনুযায়ী)",
               direct="সরাসরি ওয়ারিশ", of="এর", heirs_of="এর ওয়ারিশগণ",
               died_after="মূল মালিকের পরে মৃত", died_before="মূল মালিকের আগে মৃত",
               subtotal="শাখার মোট", grand="সর্বমোট", consolidated="একনজরে প্রত্যেকের মোট অংশ",
               selling="বিক্রয়ে অংশগ্রহণকারী", not_selling="বিক্রয়ে অংশগ্রহণ করছেন না",
               assumptions="যে তথ্যের উপর এই হিসাব দাঁড়িয়ে আছে", notes="হিসাবের টীকা",
               sign="স্বাক্ষর", date="তারিখ", prepared="প্রস্তুতকারী",
               rate="প্রতি শতাংশের দর", disclaimer="এটি পরিবারের ব্যবহারের জন্য একটি হিসাব, কোনো দলিল বা আইনগত মতামত নয়। ভগ্নাংশই চূড়ান্ত; দশমিকে সামান্য পার্থক্য থাকতে পারে। বণ্টননামা বা বিক্রয়ের আগে ওয়ারিশ সনদ ও আইনজীবীর সাথে মিলিয়ে নিন।",
               a1="মৃত ব্যক্তির ধর্ম ও মাযহাব অনুযায়ী আইন:", a1_other="মৃত ব্যক্তির ধর্ম অনুযায়ী প্রযোজ্য আইন:",
               title_other="উত্তরাধিকারীদের অংশের হিসাব",
               m_total="মোট মূল্যে প্রাপ্য (টাকা)", m_adv="বায়নার টাকায় প্রাপ্য (টাকা)", m_bal="অবশিষ্ট প্রাপ্য (টাকা)",
               m_ded="খরচ বাবদ কর্তন (টাকা)", m_net="নিট প্রাপ্য (টাকা)",
               ded_title="বিক্রয় সংক্রান্ত খরচ ও কর্তন", ded_item="বিবরণ", ded_total="মোট কর্তন",
               ded_price="বিক্রয়মূল্য", ded_net="বণ্টনযোগ্য নিট টাকা",
               m_note_ded="বিক্রয়মূল্য {total} টাকা থেকে মোট {cut} টাকা কর্তনের পর {net} টাকা বিক্রেতাদের মধ্যে বণ্টনযোগ্য। মূল্য ও কর্তন উভয়ই বিক্রেতাদের অংশের অনুপাতে পূর্ণ টাকায় ভাগ করা হয়েছে, তাই প্রত্যেকে নিজ অংশের অনুপাতে খরচ বহন করেন এবং যোগফল হুবহু মিলে।",
               m_note1="বিক্রয়মূল্য {total} টাকা বিক্রেতাদের অংশের অনুপাতে পূর্ণ টাকায় ভাগ করা হয়েছে; ভাঙতি পয়সা সমন্বয় করায় যোগফল হুবহু মিলে।",
               m_note="বিক্রয়মূল্য {total} টাকা এবং বায়না {adv} টাকা বিক্রেতাদের অংশের অনুপাতে পূর্ণ টাকায় ভাগ করা হয়েছে; ভাঙতি পয়সা সমন্বয় করায় যোগফল হুবহু মিলে।", direct_live="জীবিত সরাসরি ওয়ারিশ",
               limited="সীমিত (জীবন) স্বত্ব", excluded="অংশ পান না", a2="মৃত্যুর ক্রম এই তালিকায় যেভাবে দেখানো হয়েছে সেভাবেই ঘটেছে।",
               a3="তালিকার বাইরে আর কোনো ওয়ারিশ (স্বামী/স্ত্রী, পিতা-মাতা, সন্তান) জীবিত ছিলেন না।",
               a4="মালিক জীবদ্দশায় এই সম্পত্তি হেবা, বিক্রয় বা উইল করেননি।",
               lawname={"muslim": "মুসলিম (সুন্নি হানাফি) ফারায়েজ ও মুসলিম পারিবারিক আইন অধ্যাদেশ ১৯৬১ এর ৪ ধারা",
                        "shia": "মুসলিম (শিয়া ইসনা আশারি) উত্তরাধিকার ও মুসলিম পারিবারিক আইন অধ্যাদেশ ১৯৬১ এর ৪ ধারা",
                        "christian": "উত্তরাধিকার আইন ১৯২৫ (খ্রিস্টান)",
                        "hindu": "হিন্দু দায়ভাগ ও হিন্দু নারীর সম্পত্তির অধিকার আইন ১৯৩৭ (রূপরেখা)", "custom": "প্রদত্ত অংশ অনুযায়ী"}),
    "en": dict(title="Farayez sheet: heirs' shares", owner="Original owner (deceased)",
               died="Date of death", law="Law applied", plots="Property",
               khatian="Khatian", dag="Dag no.", area="Area (decimals)", total="Total",
               sl="No.", name="Name", rel="Relation", frac="Share", pct="Percent",
               dec="Land (decimals)", dec_total="Total land (decimals)", taka="Taka", branch="Branch", shares="Heirs' shares by branch",
               direct="Direct heirs", of="of", heirs_of=": heirs",
               died_after="died after the owner", died_before="died before the owner",
               subtotal="Branch total", grand="Grand total",
               consolidated="Each person's total at a glance",
               selling="Taking part in the sale", not_selling="Not taking part in the sale",
               assumptions="Facts this calculation rests on", notes="Calculation notes",
               sign="Signature", date="Date", prepared="Prepared by", rate="Rate per decimal",
               disclaimer="A working calculation for the family, not a deed or legal opinion. The fractions are authoritative; decimals may differ in the last digit. Check against the warish certificate and with an advocate before any partition or sale.",
               a1="Law according to the deceased's religion and school:",
               a1_other="Law according to the deceased's religion:",
               title_other="Heirs' shares (succession sheet)",
               m_total="Due from the price (taka)", m_adv="Due from the advance (taka)", m_bal="Due from the balance (taka)",
               m_ded="Share of deductions (taka)", m_net="Net due (taka)",
               ded_title="Sale expenses and deductions", ded_item="Item", ded_total="Total deductions",
               ded_price="Sale price", ded_net="Net amount to divide",
               m_note_ded="From the sale price of {total} taka, {cut} taka is deducted, leaving {net} taka to divide among the sellers. The price and the deductions are both divided in proportion to the sellers' shares, in whole taka, so each seller bears the expenses in proportion to their share and the columns add up exactly.",
               m_note1="The sale price of {total} taka is divided among the sellers in proportion to their shares, in whole taka; fractions of a taka are adjusted so the column adds up exactly.",
               m_note="The sale price of {total} taka and the advance of {adv} taka are divided among the sellers in proportion to their shares, in whole taka; fractions of a taka are adjusted so the columns add up exactly.", direct_live="Direct heirs (living)",
               limited="limited (life) estate", excluded="no share",
               a2="The deaths happened in the order shown in this list.",
               a3="No other heir (spouse, parent, child) was alive beyond those listed.",
               a4="The owner did not gift, sell or will this property in life.",
               lawname={"muslim": "Muslim (Sunni Hanafi) faraid with MFLO 1961 s.4",
                        "shia": "Muslim (Shia Ithna Ashari) rules with MFLO 1961 s.4",
                        "christian": "Succession Act 1925 (Christian)",
                        "hindu": "Hindu Dayabhaga with the 1937 Act (outline)", "custom": "shares as supplied"}),
}


def split_money(total, weights):
    """Divide whole taka in proportion to weights; the parts add up exactly
    (largest-remainder rounding)."""
    whole = sum(weights, F(0))
    exact = [F(total) * w / whole for w in weights]
    parts = [int(x) for x in exact]
    left = int(total) - sum(parts)
    order = sorted(range(len(exact)), key=lambda i: exact[i] - parts[i], reverse=True)
    for i in order[:left]:
        parts[i] += 1
    return parts


def lakh(n):
    """South Asian digit grouping: 26,69,538."""
    s = str(abs(int(n)))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return ("-" if n < 0 else "") + s


def num(x, places=4, lang="bn"):
    s = (lakh(int(inh.rnd(F(x), 0))) if places == 0
         else f"{inh.rnd(F(x), places):,.{places}f}")
    return s.translate(BN_DIG) if lang == "bn" else s


def fr(x, lang):
    s = f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)
    return s.translate(BN_DIG) if lang == "bn" else s


def rel_label(rel, lang):
    return REL_BN.get(rel, rel) if lang == "bn" else rel.replace("_", " ")


def build(data, lang, rate=None, not_selling=None, sale_total=None, advance=None, sign=None,
          by_plot=None, deductions=None, split_deductions=None):
    inh.check_family(data)
    est = data.get("estate") or {}
    if not isinstance(est, dict):
        raise inh.InputError('"estate" must be an object.')
    plots = est.get("plots") or []
    if plots and "area_decimals" in est and \
            inh.plots_area(plots) != inh.as_number(est["area_decimals"], "estate area_decimals"):
        print("WARNING: estate area_decimals differs from the total of the "
              "plots; the sheet uses the plots.")
    area = (inh.plots_area(plots) if plots else
            inh.as_number(est["area_decimals"], "estate area_decimals")
            if "area_decimals" in est else None)
    rate = (inh.as_number(rate, "--rate") if rate else
            inh.as_number(est["price_per_decimal"], "estate price_per_decimal")
            if "price_per_decimal" in est else None)
    law, totals, trace, notes = inh.compute(data)
    # branches from the trace (depth-first order)
    branches, cur = [], None
    for depth, owner, name, rel, status, frac, amt in trace:
        if depth == 0:
            cur = {"head": name, "rel": rel, "status": status, "amount": amt,
                   "members": []}
            branches.append(cur)
            if status == "alive":
                cur["members"].append((name, rel, None, amt))
        elif status == "alive" and amt > 0 and cur is not None:
            cur["members"].append((name, rel, owner.replace(" (predeceased)", ""), amt))
    multi = "একাধিক সূত্রে" if lang == "bn" else "by more than one route"
    for b in branches:  # same person reached twice inside one branch: one row
        merged = {}
        for name, rel, parent, amt in b["members"]:
            if name in merged:
                r0 = merged[name]
                merged[name] = (name, r0[1], r0[2], r0[3] + amt, True)
            else:
                merged[name] = (name, rel, parent, amt, False)
        b["members"] = [(n, r + (f" ({multi})" if dup else ""), par, amt)
                        for n, r, par, amt, dup in merged.values()]
    for b in branches:  # unlisted estates
        got = sum((m[3] for m in b["members"]), F(0))
        if got != b["amount"]:
            b["members"].append(("[" + b["head"] + ": " + ("ওয়ারিশ উল্লেখ নেই" if lang == "bn"
                                 else "heirs not listed") + "]", "", None, b["amount"] - got))
    ns = set(not_selling or data.get("not_selling", []))
    return dict(est=est, plots=plots, area=area, rate=rate, law=law, totals=totals,
                branches=[b for b in branches if b["amount"] > 0],
                excluded=[b for b in branches if b["amount"] == 0],
                notes=list(dict.fromkeys(notes)), ns=ns,
                sale=sale_of(est, sale_total, advance, deductions, split_deductions),
                by_plot=plot_split(data, plots, lang, by_plot),
                sign=sign or data.get("sign", "all"))


def plot_split(data, plots, lang, by_plot):
    """Per-plot areas and column labels when each heir's land is to be shown
    dag by dag (two or more plots), else None."""
    want = by_plot if by_plot is not None else data.get("by_plot", False)
    if not want or len(plots) < 2:
        return None
    word = "দাগ" if lang == "bn" else "Dag"
    unit = "শতাংশ" if lang == "bn" else "decimals"
    out = []
    for i, p in enumerate(plots, 1):
        name = digits(p.get("dag") or p.get("label") or i, lang)
        out.append((f"{word} {name} ({unit})", inh.as_number(p["area_decimals"], "area")))
    return out


def sale_of(est, sale_total, advance, deductions=None, split=None):
    total = sale_total if sale_total is not None else est.get("sale_total")
    if total is None:
        return None
    total = inh.as_number(total, "sale total")
    adv = advance if advance is not None else est.get("sale_advance")
    adv = inh.as_number(adv, "advance") if adv is not None else F(0)
    if total.denominator != 1 or adv.denominator != 1:
        raise inh.InputError("The sale total and the advance must be whole taka.")
    if total == 0 or adv > total:
        raise inh.InputError("The sale total must be more than zero and the "
                             "advance cannot be more than it.")
    ded = []
    for item in (deductions if deductions is not None else est.get("sale_deductions") or []):
        if isinstance(item, str):
            label, sep, amount = item.rpartition("=")
            if not sep or not label.strip():
                raise inh.InputError(f"--deduct needs LABEL=AMOUNT, got '{item}'.")
        elif isinstance(item, dict) and "label" in item and "amount" in item:
            label, amount = str(item["label"]), item["amount"]
        else:
            raise inh.InputError('Each sale deduction needs a "label" and an "amount".')
        amount = inh.as_number(amount, f"deduction '{label.strip()}'")
        if amount.denominator != 1:
            raise inh.InputError("Deductions must be whole taka.")
        ded.append((label.strip(), amount))
    if sum((a for _, a in ded), F(0)) > total:
        raise inh.InputError("The deductions add up to more than the sale total.")
    return {"total": total, "advance": adv, "deductions": ded,
            "split": bool(split if split is not None else est.get("sale_deduction_columns"))}


def money_columns(sale, weights, t):
    """Each seller's money, in whole taka, and the column headings.
    With deductions: gross, share of the deductions, net. Otherwise: total, and
    the advance and balance when an advance was given."""
    tot = split_money(sale["total"], weights)
    if sale["deductions"] and sale.get("split"):
        # one column for every deduction, each divided by share on its own
        cuts = [split_money(a, weights) for _, a in sale["deductions"]]
        rows = []
        for i in range(len(weights)):
            mine = [c[i] for c in cuts]
            rows.append([tot[i]] + mine + [tot[i] - sum(mine)])
        unit = "টাকা" if t["m_net"].endswith("(টাকা)") else "taka"
        return rows, ([t["m_total"]] + [f"{lab} ({unit})" for lab, _ in sale["deductions"]]
                      + [t["m_net"]])
    if sale["deductions"]:
        cut = split_money(sum(a for _, a in sale["deductions"]), weights)
        return ([[tot[i], cut[i], tot[i] - cut[i]] for i in range(len(weights))],
                [t["m_total"], t["m_ded"], t["m_net"]])
    adv = split_money(sale["advance"], weights) if sale["advance"] else None
    return ([[tot[i]] + ([adv[i], tot[i] - adv[i]] if adv else []) for i in range(len(weights))],
            [t["m_total"]] + ([t["m_adv"], t["m_bal"]] if adv else []))


def wide_sheet(R, nheads):
    """True when the sellers' table has too many columns for a portrait page."""
    sale = R.get("sale")
    if not sale:
        return nheads > 9
    extra = (len(sale["deductions"]) + 2 if sale["deductions"] and sale.get("split")
             else 3 if sale["deductions"] else 3 if sale["advance"] else 1)
    return nheads - 1 + extra > 10


def money_note(sale, t, lang):
    n = lambda x: num(x, 0, lang)
    if sale["deductions"]:
        cut = sum(a for _, a in sale["deductions"])
        return t["m_note_ded"].format(total=n(sale["total"]), cut=n(cut),
                                      net=n(sale["total"] - cut))
    if sale["advance"]:
        return t["m_note"].format(total=n(sale["total"]), adv=n(sale["advance"]))
    return t["m_note1"].format(total=n(sale["total"]))


def rows_for(m, R, lang):
    name, rel, parent, amt = m
    base, _, extra = rel.partition(" (")
    extra = (" (" + extra) if extra else ""
    r = [name, (f"{parent} {T[lang]['of']} " if parent and lang == "bn" else "") +
         rel_label(base, lang) + (f" {T[lang]['of']} {parent}" if parent and lang == "en" else "") + extra,
         fr(amt, lang), num(amt * 100, 4, lang) + "%"]
    if R["area"] is not None:
        for _, pa in R.get("by_plot") or []:
            r.append(num(amt * pa, 4, lang))
        r.append(num(amt * R["area"], 4, lang))
        if R["rate"] is not None:
            r.append(num(amt * R["area"] * R["rate"], 0, lang))
    return r


def make_html(data, R, lang):
    t = T[lang]; e = html.escape
    est = R["est"]
    heads = [t["sl"], t["name"], t["rel"], t["frac"], t["pct"]]
    if R["area"] is not None:
        heads += [lab for lab, _ in R.get("by_plot") or []]
        heads.append(t["dec_total"] if R.get("by_plot") else t["dec"])
        if R["rate"] is not None:
            heads.append(t["taka"])
    ncol = len(heads)
    if R["law"] not in ("muslim", "shia"):
        t = dict(t, title=t["title_other"], a1=t["a1_other"])
    o = ['<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"><title>%s</title>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Noto+Sans+Bengali:wght@400;700&display=swap">'
         % (lang, e(t["title"])), """<style>
@page{size:A4 %(orient)s;margin:12mm}
body{font-family:'Noto Sans Bengali','SolaimanLipi','Kalpurush','Nirmala UI',Vrinda,sans-serif;font-size:11.5pt;color:#111;max-width:900px;margin:20px auto;padding:0 12px}
h1{text-align:center;font-size:18pt;margin:4px 0 10px}
h2{font-size:13pt;margin:18px 0 6px}
table{border-collapse:collapse;width:100%;margin:6px 0 12px}
th,td{border:1px solid #333;padding:4px 7px}
th{background:#e8eef7}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
tr.b td{background:#fff3c4;font-weight:bold}
tr.g td{background:#dff0d8;font-weight:bold}
tr.ns td{color:#8a1f11}
.meta td{border:0;padding:2px 8px}
.small{font-size:9.5pt;color:#444}
.sig td{height:34px}
ul{margin:4px 0 4px 18px;padding:0}
@media print{body{margin:0;max-width:none;font-size:10pt}th,td{padding:3px 6px}h1{font-size:15pt}h2{font-size:11.5pt;margin:12px 0 4px;break-after:avoid}tr{break-inside:avoid}.sig td{height:28px}}
</style></head><body>""", f"<h1>{e(t['title'])}</h1>", '<table class="meta">']
    meta = [(t["owner"], data.get("propositus", "")),
            (t["died"], digits(data.get("propositus_died", ""), lang)),
            (t["law"], t["lawname"].get(R["law"], R["law"]))]
    lab = (("মৌজা: ", "জে.এল. নং: ", "উপজেলা: ", "জেলা: ") if lang == "bn"
           else ("Mouza: ", "J.L. no.: ", "Upazila: ", "District: "))
    loc = ", ".join(l + str(est[k]) for l, k in zip(lab, ("mouza", "jl_no", "upazila", "district"))
                    if est.get(k))
    if est.get("label"):
        meta.append((t["plots"], est["label"]))
    if loc:
        meta.append(("", loc))
    if R["rate"] is not None:
        meta.append((t["rate"], num(R["rate"], 0, lang)))
    for k, v in meta:
        if v:
            o.append(f"<tr><td><b>{e(k)}</b></td><td>{e(str(v))}</td></tr>")
    o.append("</table>")
    if R["plots"]:
        o.append(f"<h2>{e(t['plots'])}</h2><table><tr><th>{t['sl']}</th><th>{t['khatian']}</th>"
                 f"<th>{t['dag']}</th><th>{t['area']}</th></tr>")
        for i, p in enumerate(R["plots"], 1):
            o.append(f"<tr><td class=n>{num(i, 0, lang)}</td><td>{e(digits(p.get('khatian', ''), lang))}</td>"
                     f"<td>{e(digits(p.get('dag', ''), lang))}</td><td class=n>{num(F(str(p['area_decimals'])), 4, lang)}</td></tr>")
        o.append(f"<tr class=g><td colspan=3>{t['total']}</td><td class=n>{num(R['area'], 4, lang)}</td></tr></table>")

    def line(cells, cls=""):
        tds = "".join(f"<td{' class=n' if i == 0 or i >= 3 else ''}>{e(str(c))}</td>"
                      for i, c in enumerate(cells))
        return f"<tr{' class=' + cls if cls else ''}>{tds}</tr>"

    def total_cells(label, amt):
        c = ["", label, "", fr(amt, lang), num(amt * 100, 4, lang) + "%"]
        if R["area"] is not None:
            for _, pa in R.get("by_plot") or []:
                c.append(num(amt * pa, 4, lang))
            c.append(num(amt * R["area"], 4, lang))
            if R["rate"] is not None:
                c.append(num(amt * R["area"] * R["rate"], 0, lang))
        return c

    o.append(f"<h2>{e(t['shares'])}</h2><table><tr>" + "".join(f"<th>{e(h)}</th>" for h in heads) + "</tr>")
    n = 0
    prev_branch = False
    for b in R["branches"]:
        single = b["status"] == "alive"
        if not single:
            st = t["died_after"] if b["status"] == "died_after" else t["died_before"]
            lab = (f"{b['head']} ({rel_label(b['rel'], lang)}, {st}) {t['heirs_of']}"
                   if lang == "bn" else
                   f"Heirs of {b['head']} ({rel_label(b['rel'], lang)}, {st})")
            o.append(line(total_cells(lab + ": " + t["subtotal"].lower()
                                      if lang == "en" else lab + ": " + t["subtotal"],
                                      b["amount"]), "b"))
        elif prev_branch:
            o.append(f'<tr class=b><td></td><td colspan={ncol - 1}>{e(t["direct_live"])}</td></tr>')
        prev_branch = not single
        for m in b["members"]:
            n += 1
            o.append(line([num(n, 0, lang)] + rows_for(m, R, lang),
                          "ns" if m[0] in R["ns"] else ""))
    grand = sum(R["totals"].values(), F(0))
    o.append(line(total_cells(t["grand"], grand), "g"))
    o.append("</table>")
    if R["excluded"]:
        o.append("<p class=small>" + ("অংশ পান না: " if lang == "bn" else "No share: ") +
                 e(", ".join(f"{b['head']} ({rel_label(b['rel'], lang)})" for b in R["excluded"])) + "</p>")

    # consolidated / selling split
    people = [(k, v) for k, v in R["totals"].items() if v > 0]
    groups = ([(t["selling"], [p for p in people if p[0] not in R["ns"]]),
               (t["not_selling"], [p for p in people if p[0] in R["ns"]])]
              if R["ns"] else [(t["consolidated"], people)])
    sale = R.get("sale")
    for gi, (title, plist) in enumerate(groups):
        if not plist:
            continue
        money = None
        if sale and gi == 0:      # the sellers (or everyone, when all are selling)
            money, mheads = money_columns(sale, [amt for _, amt in plist], t)
            if sale["deductions"]:
                o.append(f"<h2>{e(t['ded_title'])}</h2><table><tr><th>{e(t['sl'])}</th>"
                         f"<th>{e(t['ded_item'])}</th><th>{e(t['taka'])}</th></tr>")
                for i, (label, a_) in enumerate(sale["deductions"], 1):
                    o.append(f"<tr><td class=n>{num(i, 0, lang)}</td><td>{e(label)}</td>"
                             f"<td class=n>{num(a_, 0, lang)}</td></tr>")
                cut = sum(a_ for _, a_ in sale["deductions"])
                o.append(f"<tr class=g><td></td><td>{e(t['ded_total'])}</td>"
                         f"<td class=n>{num(cut, 0, lang)}</td></tr>"
                         f"<tr><td></td><td>{e(t['ded_price'])}</td>"
                         f"<td class=n>{num(sale['total'], 0, lang)}</td></tr>"
                         f"<tr class=g><td></td><td>{e(t['ded_net'])}</td>"
                         f"<td class=n>{num(sale['total'] - cut, 0, lang)}</td></tr></table>")
        o.append(f"<h2>{e(title)}</h2><table><tr>" + "".join(
            f"<th>{e(h)}</th>" for h in [heads[0], heads[1]] + heads[3:]
            + (mheads if money else [])) + "</tr>")
        sub = F(0)
        for i, (name, amt) in enumerate(plist, 1):
            sub += amt
            c = total_cells("", amt)[3:] + ([num(x, 0, lang) for x in money[i - 1]] if money else [])
            o.append("<tr><td class=n>%s</td><td>%s</td>%s</tr>" % (
                num(i, 0, lang), e(name), "".join(f"<td class=n>{e(x)}</td>" for x in c)))
        c = total_cells("", sub)[3:] + ([num(sum(col), 0, lang) for col in zip(*money)] if money else [])
        o.append(f"<tr class=g><td></td><td>{t['total']}</td>" +
                 "".join(f"<td class=n>{e(x)}</td>" for x in c) + "</tr></table>")
        if money:
            o.append("<p class=small>" + e(money_note(sale, t, lang)) + "</p>")

    o.append(f"<h2>{e(t['assumptions'])}</h2><ul>")
    o.append(f"<li>{e(t['a1'])} {e(t['lawname'].get(R['law'], R['law']))}</li>")
    for k in ("a2", "a3", "a4"):
        o.append(f"<li>{e(t[k])}</li>")
    for x in data.get("notes_" + lang, data.get("notes", [])):
        o.append(f"<li>{e(x)}</li>")
    o.append("</ul>")
    if R["notes"]:
        o.append(f"<h2>{e(t['notes'])}</h2><ul class=small>" +
                 "".join(f"<li>{e(inh.note_bn(x) if lang == 'bn' else x)}</li>"
                         for x in R["notes"]) + "</ul>")
    if R.get("sign") != "none":
        o.append(f"<h2>{e(t['sign'])}</h2><table class=sig><tr><th>{t['sl']}</th><th>{t['name']}</th>"
                 f"<th>{t['sign']}</th><th>{t['date']}</th></tr>")
        signers = ([p for p in people if p[0] not in R["ns"]]
                   if R.get("sign") == "sellers" and R["ns"] else people)
        for i, (name, _) in enumerate(signers, 1):
            o.append(f"<tr><td class=n>{num(i, 0, lang)}</td><td>{e(name)}</td><td></td><td></td></tr>")
        o.append("</table>")
    today = datetime.date.today().strftime("%d/%m/%Y")
    if data.get("prepared_by"):    # no empty "prepared by" line on the sheet
        o.append(f"<p class=small>{e(t['prepared'])}: {e(data['prepared_by'])} &nbsp; "
                 f"{e(t['date'])}: {today.translate(BN_DIG) if lang == 'bn' else today}</p>")
    o.append(f"<p class=small>{e(t['disclaimer'])}</p></body></html>")
    return "\n".join(o).replace("%(orient)s", "landscape" if wide_sheet(R, len(heads)) else "portrait")


# South Asian grouping (26,69,520) as an Excel number format
TAKA_FMT = '[>=10000000]##\\,##\\,##\\,##0;[>=100000]##\\,##\\,##0;##,##0'


def fill_xlsx(ws, data, R, lang, notes):
    """The whole sheet as one Excel worksheet. Percentages, land and totals are
    formulas, so changing a plot's area recalculates every share of land."""
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    t = T[lang]
    if R["law"] not in ("muslim", "shia"):
        t = dict(t, title=t["title_other"], a1=t["a1_other"])
    L = lambda x: localise(str(x), data, lang)
    ws.title = "ফারায়েজ" if lang == "bn" else "Shares"
    ws.sheet_view.showGridLines = False
    thin = Side(style="thin", color="555555")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    FONT = "Arial"
    head_fill = PatternFill("solid", fgColor="DDE7F5")
    branch_fill = PatternFill("solid", fgColor="FFF3C4")
    total_fill = PatternFill("solid", fgColor="DFF0D8")
    red = "8A1F11"
    widths = (8, 34, 34, 11, 13, 15, 24)
    for i, w in enumerate(widths):
        ws.column_dimensions["ABCDEFG"[i]].width = w
    has_area = R["area"] is not None
    bp = R.get("by_plot") or []
    ncol = (6 + len(bp)) if has_area else 5
    LET = "ABCDEFGHIJKLMNOP"
    land_heads = ([lab for lab, _ in bp] + [t["dec_total"]]) if bp else [t["dec"]]
    plot_refs = []
    for i in range(len(bp)):
        ws.column_dimensions[LET[5 + i]].width = 15
    if has_area:
        ws.column_dimensions[LET[ncol - 1]].width = 16
    row = [1]

    def put(col, value, bold=False, fill=None, fmt=None, color=None, align=None, border=True):
        c = ws.cell(row=row[0], column=col, value=value)
        c.font = Font(name=FONT, size=11, bold=bold, color=color)
        if fill:
            c.fill = fill
        if fmt:
            c.number_format = fmt
        if border:
            c.border = box
        c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=True)
        return c

    def text_row(value, bold=False, size=11, cols=None, height=None):
        cols = cols or max(7, ncol + 1)
        ws.merge_cells(start_row=row[0], start_column=1, end_row=row[0], end_column=cols)
        c = ws.cell(row=row[0], column=1, value=value)
        c.font = Font(name=FONT, size=size, bold=bold)
        c.alignment = Alignment(wrap_text=True, vertical="top",
                                horizontal="center" if size > 12 else None)
        ws.row_dimensions[row[0]].height = height or max(16, 16 * (1 + len(str(value)) // 95))
        row[0] += 1

    def header(labels):
        for i, h in enumerate(labels, 1):
            put(i, h, bold=True, fill=head_fill, align="center")
        row[0] += 1

    text_row(t["title"], bold=True, size=15, height=26)
    if data.get("propositus"):
        text_row(f"{t['owner']}: {L(data['propositus'])}")
    if data.get("propositus_died"):
        text_row(f"{t['died']}: {digits(data['propositus_died'], lang)}")
    text_row(f"{t['law']}: {t['lawname'].get(R['law'], R['law'])}")
    est = R["est"]
    lab = (("মৌজা: ", "জে.এল. নং: ", "উপজেলা: ", "জেলা: ") if lang == "bn"
           else ("Mouza: ", "J.L. no.: ", "Upazila: ", "District: "))
    loc = ", ".join(l + str(est[k]) for l, k in zip(lab, ("mouza", "jl_no", "upazila", "district"))
                    if est.get(k))
    if loc:
        text_row(L(loc))
    row[0] += 1

    area_ref = None
    if R["plots"]:
        text_row(t["plots"], bold=True, size=12)
        header([t["sl"], t["khatian"], t["dag"], t["area"]])
        first = row[0]
        for i, p in enumerate(R["plots"], 1):
            put(1, i, align="center"); put(2, digits(p.get("khatian", ""), lang))
            put(3, digits(p.get("dag", ""), lang))
            put(4, float(inh.as_number(p["area_decimals"], "area")), fmt="0.0000")
            plot_refs.append(f"$D${row[0]}")
            row[0] += 1
        put(1, "", fill=total_fill); put(2, t["total"], bold=True, fill=total_fill)
        put(3, "", fill=total_fill)
        put(4, f"=SUM(D{first}:D{row[0] - 1})", bold=True, fill=total_fill, fmt="0.0000")
        area_ref = f"$D${row[0]}"
        row[0] += 2
    elif has_area:
        put(2, t["area"], bold=True); put(4, float(R["area"]), fmt="0.0000")
        area_ref = f"$D${row[0]}"
        row[0] += 2

    def share_cells(amt, bold=False, fill=None, color=None, formula=None):
        put(4, fr(amt, "en"), bold=bold, fill=fill, color=color, align="right")
        put(5, formula or f"={amt.numerator}/{amt.denominator}", bold=bold, fill=fill,
            color=color, fmt="0.0000%")
        if has_area:
            for i in range(len(bp)):
                put(6 + i, f"=E{row[0]}*{plot_refs[i]}", bold=bold, fill=fill, color=color,
                    fmt="0.0000")
            put(ncol, f"=E{row[0]}*{area_ref}", bold=bold, fill=fill, color=color, fmt="0.0000")

    text_row(t["shares"], bold=True, size=12)
    header([t["sl"], t["name"], t["rel"], t["frac"], t["pct"]] + (land_heads if has_area else []))
    n, prev_branch, person_rows = 0, False, []
    for b in R["branches"]:
        single = b["status"] == "alive"
        if not single:
            st = t["died_after"] if b["status"] == "died_after" else t["died_before"]
            label = (f"{b['head']} ({rel_label(b['rel'], lang)}, {st}) {t['heirs_of']}: {t['subtotal']}"
                     if lang == "bn" else
                     f"Heirs of {b['head']} ({rel_label(b['rel'], lang)}, {st}): branch total")
            put(1, "", fill=branch_fill); put(2, L(label), bold=True, fill=branch_fill)
            put(3, "", fill=branch_fill)
            k = len(b["members"])
            share_cells(b["amount"], bold=True, fill=branch_fill,
                        formula=f"=SUM(E{row[0] + 1}:E{row[0] + k})")
            ws.row_dimensions[row[0]].height = 32
            row[0] += 1
        elif prev_branch:
            for c in range(1, ncol + 1):
                put(c, t["direct_live"] if c == 2 else "", bold=True, fill=branch_fill)
            row[0] += 1
        prev_branch = not single
        for m in b["members"]:
            n += 1
            cells = rows_for(m, R, lang)
            color = red if m[0] in R["ns"] else None
            put(1, n, color=color, align="center"); put(2, L(cells[0]), color=color)
            put(3, L(cells[1]), color=color)
            share_cells(m[3], color=color)
            person_rows.append(row[0])
            row[0] += 1
    put(1, "", fill=total_fill); put(2, t["grand"], bold=True, fill=total_fill)
    put(3, "", fill=total_fill)
    put(4, "", fill=total_fill)
    put(5, "=" + "+".join(f"E{r}" for r in person_rows), bold=True, fill=total_fill, fmt="0.0000%")
    if has_area:
        for i in range(len(bp)):
            put(6 + i, f"=E{row[0]}*{plot_refs[i]}", bold=True, fill=total_fill, fmt="0.0000")
        put(ncol, f"=E{row[0]}*{area_ref}", bold=True, fill=total_fill, fmt="0.0000")
    row[0] += 2

    people = [(k, v) for k, v in R["totals"].items() if v > 0]
    groups = ([(t["selling"], [p for p in people if p[0] not in R["ns"]]),
               (t["not_selling"], [p for p in people if p[0] in R["ns"]])]
              if R["ns"] else [(t["consolidated"], people)])
    sale = R.get("sale")
    for gi, (title, plist) in enumerate(groups):
        if not plist:
            continue
        money = None
        if sale and gi == 0:
            money, mheads = money_columns(sale, [amt for _, amt in plist], t)
            if sale["deductions"]:
                text_row(t["ded_title"], bold=True, size=12)
                header([t["sl"], t["ded_item"], "", t["taka"]])
                ws.merge_cells(start_row=row[0] - 1, start_column=2, end_row=row[0] - 1, end_column=3)
                d1 = row[0]
                for i, (label, a_) in enumerate(sale["deductions"], 1):
                    put(1, i, align="center"); put(2, L(label)); put(3, "")
                    ws.merge_cells(start_row=row[0], start_column=2, end_row=row[0], end_column=3)
                    put(4, int(a_), fmt=TAKA_FMT)
                    row[0] += 1
                for label, value, fill in (
                        (t["ded_total"], f"=SUM(D{d1}:D{row[0] - 1})", total_fill),
                        (t["ded_price"], int(sale["total"]), None),
                        (t["ded_net"], f"=D{row[0] + 1}-D{row[0]}", total_fill)):
                    put(1, "", fill=fill); put(2, label, bold=True, fill=fill); put(3, "", fill=fill)
                    ws.merge_cells(start_row=row[0], start_column=2, end_row=row[0], end_column=3)
                    put(4, value if not str(value).startswith("=D") else
                        f"=D{row[0] - 1}-D{row[0] - 2}", bold=True, fill=fill, fmt=TAKA_FMT)
                    row[0] += 1
                row[0] += 1
        text_row(title, bold=True, size=12)
        header([t["sl"], t["name"], "", t["frac"], t["pct"]] + (land_heads if has_area else [])
               + (mheads if money else []))
        for extra in range(1, len(money[0]) + 1 if money else 0):
            ws.column_dimensions[LET[ncol + extra - 1]].width = 24
        ws.merge_cells(start_row=row[0] - 1, start_column=2, end_row=row[0] - 1, end_column=3)
        first = row[0]
        for i, (name, amt) in enumerate(plist, 1):
            put(1, i, align="center"); put(2, L(name)); put(3, "")
            ws.merge_cells(start_row=row[0], start_column=2, end_row=row[0], end_column=3)
            share_cells(amt)
            for j, v in enumerate(money[i - 1] if money else []):
                last = len(money[i - 1]) - 1
                if sale["deductions"] and j == last:   # net = gross - deductions
                    v = (f"={LET[ncol]}{row[0]}-SUM({LET[ncol + 1]}{row[0]}:"
                         f"{LET[ncol + last - 1]}{row[0]})")
                put(ncol + 1 + j, v, fmt=TAKA_FMT)
            row[0] += 1
        last = row[0] - 1
        put(1, "", fill=total_fill); put(2, t["total"], bold=True, fill=total_fill)
        put(3, "", fill=total_fill); put(4, "", fill=total_fill)
        put(5, f"=SUM(E{first}:E{last})", bold=True, fill=total_fill, fmt="0.0000%")
        if has_area:
            for c in range(6, ncol + 1):
                put(c, f"=SUM({LET[c - 1]}{first}:{LET[c - 1]}{last})", bold=True,
                    fill=total_fill, fmt="0.0000")
        for j in range(len(money[0]) if money else 0):
            col = LET[ncol + j]
            put(ncol + 1 + j, f"=SUM({col}{first}:{col}{last})", bold=True, fill=total_fill,
                fmt=TAKA_FMT)
        row[0] += 1
        if money:
            text_row(money_note(sale, t, lang))
        row[0] += 1

    text_row(t["assumptions"], bold=True, size=12)
    lines = [f"{t['a1']} {t['lawname'].get(R['law'], R['law'])}", t["a2"], t["a3"], t["a4"]]
    lines += list(data.get("notes_" + lang, data.get("notes", [])))
    for x in lines:
        text_row("• " + L(x))
    if notes:
        row[0] += 1
        text_row(t["notes"], bold=True, size=12)
        for x in notes:
            text_row("• " + x)
    if R.get("sign") != "none":
        row[0] += 1
        text_row(t["sign"], bold=True, size=12)
        header([t["sl"], t["name"], t["sign"], t["date"]])
        signers = ([p for p in people if p[0] not in R["ns"]]
                   if R.get("sign") == "sellers" and R["ns"] else people)
        for i, (name, _) in enumerate(signers, 1):
            put(1, i, align="center"); put(2, L(name)); put(3, ""); put(4, "")
            ws.row_dimensions[row[0]].height = 30
            row[0] += 1
    row[0] += 1
    text_row(t["disclaimer"])
    ws.page_setup.orientation = "landscape" if wide_sheet(R, ncol) else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def flat_rows(R, lang):
    t = T[lang]
    heads = [t["branch"], t["name"], t["rel"], t["frac"], t["pct"]]
    if R["area"] is not None:
        heads.append(t["dec"])
        if R["rate"] is not None:
            heads.append(t["taka"])
    rows = [heads]
    for b in R["branches"]:
        for m in b["members"]:
            rows.append([b["head"]] + rows_for(m, R, lang))
    return rows


def localise(text, data, lang):
    """Swap names for the forms given under names_<lang> in the family file."""
    mp = dict(data.get("names_" + lang) or {})
    mp["[limited estate]"] = "[" + T[lang]["limited"] + "]"
    mp["(excluded, no share)"] = "(" + T[lang]["excluded"] + ")"
    for k in sorted(mp, key=len, reverse=True):
        text = text.replace(html.escape(k), html.escape(mp[k])).replace(k, mp[k])
    return text


def write_one(data, lang, base, a):
    try:
        R = build(data, lang, a.rate,
                  [x.strip() for x in a.not_selling.split(",")] if a.not_selling else None,
                  a.sale_total, a.advance, a.sign, True if a.by_plot else None,
                  a.deduct or None, True if a.deduct_columns else None)
    except inh.InputError as e:
        sys.exit(f"Input problem: {e}")
    unknown = R["ns"] - set(R["totals"])
    if unknown:
        print("WARNING: not-selling names not found among heirs:", ", ".join(sorted(unknown)))
    folder = os.path.dirname(os.path.abspath(base))
    if not os.path.isdir(folder):
        sys.exit(f"Input problem: the output folder does not exist: {folder}")
    with open(base + ".html", "w", encoding="utf-8") as fh:
        fh.write(localise(make_html(data, R, lang), data, lang))
    print("Wrote", base + ".html")
    if a.pdf:
        pspec = importlib.util.spec_from_file_location(
            "pdf_out", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pdf_out.py"))
        pdf_out = importlib.util.module_from_spec(pspec)
        pspec.loader.exec_module(pdf_out)
        pdf_out.report(base + ".html")
    rows = [[localise(str(c), data, lang) for c in r] for r in flat_rows(R, lang)]
    notes = [localise(inh.note_bn(x) if lang == "bn" else x, data, lang)
             for x in R["notes"]]
    if a.csv:
        with open(base + ".csv", "w", encoding="utf-8-sig", newline="") as fh:
            csv.writer(fh).writerows(rows)
        print("Wrote", base + ".csv")
    if a.xlsx:
        try:
            import openpyxl
        except ImportError:
            print("openpyxl is not installed, so no .xlsx (pip install openpyxl); "
                  "the CSV opens in Excel.")
        else:
            wb = openpyxl.Workbook()
            fill_xlsx(wb.active, data, R, lang, notes)
            wb.save(base + ".xlsx")
            print("Wrote", base + ".xlsx")
    grand = sum(R["totals"].values(), F(0))
    if grand != 1:
        print("WARNING: shares do not add up to the whole estate.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("family")
    ap.add_argument("--lang", choices=["bn", "en", "both"], default="bn",
                    help="both writes <out>-bn and <out>-en")
    ap.add_argument("--out", help="output path without extension")
    ap.add_argument("--rate", help="price per decimal")
    ap.add_argument("--not-selling", help="comma-separated names")
    ap.add_argument("--sale-total", help="agreed price in whole taka (as in the "
                    "bayna): adds each seller's money to the sellers' table")
    ap.add_argument("--advance", help="advance (bayna) paid, in whole taka: adds "
                    "each seller's part of the advance and of the balance")
    ap.add_argument("--deduct", action="append", metavar="LABEL=AMOUNT",
                    help="an expense to take out of the sale total before dividing "
                    "(repeatable); each seller bears it in proportion to their share")
    ap.add_argument("--deduct-columns", action="store_true",
                    help="give every deduction its own column in the sellers' table")
    ap.add_argument("--by-plot", action="store_true",
                    help="show each heir's land dag by dag (one column per plot) "
                    "as well as the total")
    ap.add_argument("--sign", choices=["all", "sellers", "none"],
                    help="who gets a signature line (default all heirs; "
                    "none leaves the signature block out)")
    ap.add_argument("--pdf", action="store_true",
                    help="also write a PDF (needs Chrome/Chromium/Edge, WeasyPrint "
                    "or LibreOffice on the machine)")
    ap.add_argument("--xlsx", action="store_true",
                    help="also write the full sheet as an Excel workbook (needs openpyxl)")
    ap.add_argument("--csv", action="store_true")
    a = ap.parse_args()
    try:
        with open(a.family, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as e:
        sys.exit(f"Input problem: cannot read {a.family}: {e}")
    base = a.out or os.path.splitext(a.family)[0] + "-farayez"
    if a.lang == "both":
        for lg in ("bn", "en"):
            write_one(data, lg, f"{base}-{lg}", a)
    else:
        write_one(data, a.lang, base, a)


if __name__ == "__main__":
    try:
        main()
    except (OverflowError, RecursionError, ArithmeticError, OSError,
            TypeError, AttributeError, KeyError, ValueError) as e:
        sys.exit(f"Input problem: {type(e).__name__}: {e}. Check the family "
                 "file against --help.")
