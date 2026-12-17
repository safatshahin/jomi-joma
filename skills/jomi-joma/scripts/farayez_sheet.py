#!/usr/bin/env python3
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
block; --sign none leaves the block out. Names print as written in the family file; to show them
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
               dec="জমি (শতাংশ)", taka="টাকা", branch="শাখা", shares="ওয়ারিশদের অংশ (শাখা অনুযায়ী)",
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
               dec="Land (decimals)", taka="Taka", branch="Branch", shares="Heirs' shares by branch",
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


def build(data, lang, rate=None, not_selling=None, sale_total=None, advance=None, sign=None):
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
                sale=sale_of(est, sale_total, advance),
                sign=sign or data.get("sign", "all"))


def sale_of(est, sale_total, advance):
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
    return {"total": total, "advance": adv}


def rows_for(m, R, lang):
    name, rel, parent, amt = m
    base, _, extra = rel.partition(" (")
    extra = (" (" + extra) if extra else ""
    r = [name, (f"{parent} {T[lang]['of']} " if parent and lang == "bn" else "") +
         rel_label(base, lang) + (f" {T[lang]['of']} {parent}" if parent and lang == "en" else "") + extra,
         fr(amt, lang), num(amt * 100, 4, lang) + "%"]
    if R["area"] is not None:
        r.append(num(amt * R["area"], 4, lang))
        if R["rate"] is not None:
            r.append(num(amt * R["area"] * R["rate"], 0, lang))
    return r


def make_html(data, R, lang):
    t = T[lang]; e = html.escape
    est = R["est"]
    heads = [t["sl"], t["name"], t["rel"], t["frac"], t["pct"]]
    if R["area"] is not None:
        heads.append(t["dec"])
        if R["rate"] is not None:
            heads.append(t["taka"])
    ncol = len(heads)
    if R["law"] not in ("muslim", "shia"):
        t = dict(t, title=t["title_other"], a1=t["a1_other"])
    o = ['<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"><title>%s</title>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Noto+Sans+Bengali:wght@400;700&display=swap">'
         % (lang, e(t["title"])), """<style>
@page{size:A4;margin:14mm}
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
@media print{body{margin:0;max-width:none}tr,h2{break-inside:avoid}}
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
            w = [amt for _, amt in plist]
            tot = split_money(sale["total"], w)
            adv = split_money(sale["advance"], w) if sale["advance"] else None
            money = [[tot[i]] + ([adv[i], tot[i] - adv[i]] if adv else [])
                     for i in range(len(plist))]
            mheads = [t["m_total"]] + ([t["m_adv"], t["m_bal"]] if adv else [])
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
            o.append("<p class=small>" + e(
                t["m_note"].format(total=num(sale["total"], 0, lang),
                                   adv=num(sale["advance"], 0, lang))
                if sale["advance"] else
                t["m_note1"].format(total=num(sale["total"], 0, lang))) + "</p>")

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
    o.append(f"<p class=small>{e(t['prepared'])}: {e(data.get('prepared_by', ''))} &nbsp; "
             f"{e(t['date'])}: {today.translate(BN_DIG) if lang == 'bn' else today}</p>")
    o.append(f"<p class=small>{e(t['disclaimer'])}</p></body></html>")
    return "\n".join(o)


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
                  a.sale_total, a.advance, a.sign)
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
            from openpyxl.styles import Font, PatternFill
        except ImportError:
            print("openpyxl is not installed, so no .xlsx (pip install openpyxl); "
                  "the CSV opens in Excel.")
        else:
            wb = openpyxl.Workbook(); ws = wb.active; ws.title = "ফারায়েজ" if lang == "bn" else "Shares"
            for r in rows:
                ws.append(r)
            for c in ws[1]:
                c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DDE7F5")
            for col, w in zip("ABCDEFG", (22, 28, 26, 12, 12, 14, 16)):
                ws.column_dimensions[col].width = w
            if notes:
                wn = wb.create_sheet(T[lang]["notes"][:31])
                for x in notes:
                    wn.append([x])
                wn.column_dimensions["A"].width = 120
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
    ap.add_argument("--sign", choices=["all", "sellers", "none"],
                    help="who gets a signature line (default all heirs; "
                    "none leaves the signature block out)")
    ap.add_argument("--xlsx", action="store_true")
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
