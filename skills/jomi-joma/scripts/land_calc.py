#!/usr/bin/env python3
"""Land arithmetic for Bangladesh: units, shares, prices, deadlines.

Subcommands
  convert   Convert an area between units.
            land_calc.py convert 58 decimal
            land_calc.py convert 5 katha --to sqft
            land_calc.py convert 2 kani --define kani=40     (local unit, in decimals)
  share     Area and money for a share of a plot.
            land_calc.py share 114 --fraction 1/3
            land_calc.py share 4.82 --fraction 9/13 --rate 800000
  ana       Convert the old ana-gonda-kora-kranti-til share notation.
            land_calc.py ana --ana 5 --gonda 6 --kora 2 --area 120
  price     Check a sale or bayna calculation.
            land_calc.py price --area 3.3369 --rate 800000 --paid 800000
  deadline  Count days, months or years from a date (flags Friday/Saturday).
            land_calc.py deadline 2026-12-20 120
            land_calc.py deadline 2026-12-16 --months 2
  bndate    Gregorian date to the Bangla calendar.
            land_calc.py bndate 2026-12-20
  words     A number in Bengali digits and words, and as money for a deed.
            land_calc.py words 2669520 3.3369
  sum       Add plot areas and compare with a stated total.
            land_calc.py sum 0.340 4.480 --expect 4.82
  preempt   Deposit needed to file a pre-emption case.
            land_calc.py preempt --price 1200000 --deed-date 2026-11-10 --filing-date 2026-12-17 --knowledge-date 2026-12-16
            land_calc.py preempt --price 1200000 --law nat
  regcost   Itemised registration cost from rates YOU supply (look them up first).
            land_calc.py regcost --value 2000000 --stamp 1.5 --regfee 1 --local 3 --source 3

Standard (government) values: 1 acre = 100 decimals (shotangsho);
1 decimal = 435.6 sq ft; 1 katha = 1.65 decimals = 718.74 sq ft (often quoted as 720);
1 bigha = 20 katha = 33 decimals. Katha, bigha, kani, gonda, kora and
chhatak differ by district: when a document or person uses a local
measure, ask what it equals there and pass it with --define.
"""
import argparse
import re
import datetime
import sys
from fractions import Fraction as F

SQFT_PER_DEC = F(4356, 10)
UNITS = {  # in decimals
    "decimal": F(1), "shotangsho": F(1), "shotok": F(1), "dec": F(1),
    "acre": F(100), "ekor": F(100),
    "ajutangsho": F(1, 100),
    "katha": F(165, 100),
    "bigha": F(33),
    "chhatak": F(165, 1600),
    "sqft": 1 / SQFT_PER_DEC,
    "sqm": F(107639104, 10**7) / SQFT_PER_DEC,
    "sqyd": 9 / SQFT_PER_DEC, "gaj": 9 / SQFT_PER_DEC,
    "hectare": F(107639104, 10**3) / SQFT_PER_DEC,
}
SHOW = ["decimal", "acre", "katha", "bigha", "sqft", "sqm", "hectare"]

BN_DIG = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
BN_1_99 = ("শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয় দশ এগারো বারো তেরো চৌদ্দ পনেরো ষোল "
           "সতেরো আঠারো উনিশ বিশ একুশ বাইশ তেইশ চব্বিশ পঁচিশ ছাব্বিশ সাতাশ আটাশ ঊনত্রিশ "
           "ত্রিশ একত্রিশ বত্রিশ তেত্রিশ চৌত্রিশ পঁয়ত্রিশ ছত্রিশ সাঁইত্রিশ আটত্রিশ ঊনচল্লিশ "
           "চল্লিশ একচল্লিশ বিয়াল্লিশ তেতাল্লিশ চুয়াল্লিশ পঁয়তাল্লিশ ছেচল্লিশ সাতচল্লিশ "
           "আটচল্লিশ ঊনপঞ্চাশ পঞ্চাশ একান্ন বায়ান্ন তিপ্পান্ন চুয়ান্ন পঞ্চান্ন ছাপ্পান্ন "
           "সাতান্ন আটান্ন ঊনষাট ষাট একষট্টি বাষট্টি তেষট্টি চৌষট্টি পঁয়ষট্টি ছেষট্টি "
           "সাতষট্টি আটষট্টি ঊনসত্তর সত্তর একাত্তর বাহাত্তর তিয়াত্তর চুয়াত্তর পঁচাত্তর "
           "ছিয়াত্তর সাতাত্তর আটাত্তর ঊনআশি আশি একাশি বিরাশি তিরাশি চুরাশি পঁচাশি ছিয়াশি "
           "সাতাশি আটাশি ঊননব্বই নব্বই একানব্বই বিরানব্বই তিরানব্বই চুরানব্বই পঁচানব্বই "
           "ছিয়ানব্বই সাতানব্বই আটানব্বই নিরানব্বই").split()
assert len(BN_1_99) == 100


def lakh_group(n):
    s = str(abs(int(n)))
    if len(s) > 3:
        head, tail, parts = s[:-3], s[-3:], []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return s


def bn_words(n):
    n = int(n)
    if n == 0:
        return BN_1_99[0]
    out = []
    crore, n = divmod(n, 10_000_000)
    if crore:
        out.append(bn_words(crore) + " কোটি")
    lakh, n = divmod(n, 100_000)
    if lakh:
        out.append(BN_1_99[lakh] + " লক্ষ")
    th, n = divmod(n, 1000)
    if th:
        out.append(BN_1_99[th] + " হাজার")
    h, n = divmod(n, 100)
    if h:
        out.append(BN_1_99[h] + "শত")
    if n:
        out.append(BN_1_99[n])
    return " ".join(out)


def bn_money(x):
    """'২৬,৬৯,৫২০/- (ছাব্বিশ লক্ষ ঊনসত্তর হাজার পাঁচশত বিশ) টাকা'"""
    whole = int(round(float(x)))
    return f"{lakh_group(whole).translate(BN_DIG)}/- ({bn_words(whole)}) টাকা"


BN_MONTHS = ["বৈশাখ", "জ্যৈষ্ঠ", "আষাঢ়", "শ্রাবণ", "ভাদ্র", "আশ্বিন", "কার্তিক",
             "অগ্রহায়ণ", "পৌষ", "মাঘ", "ফাল্গুন", "চৈত্র"]
BN_DAYS = ["সোমবার", "মঙ্গলবার", "বুধবার", "বৃহস্পতিবার", "শুক্রবার", "শনিবার", "রবিবার"]


def to_bangla_date(d):
    """Official Bangladesh calendar (2019 revision): 1 Boishakh = 14 April;
    first six months 31 days, then 30, Falgun 29 (30 in a Gregorian leap year)."""
    start = datetime.date(d.year, 4, 14)
    if d < start:
        start = datetime.date(d.year - 1, 4, 14)
    by = start.year - 593
    leap = (start.year + 1) % 4 == 0 and ((start.year + 1) % 100 != 0 or (start.year + 1) % 400 == 0)
    lengths = [31] * 6 + [30] * 4 + [30 if leap else 29] + [30]
    n = (d - start).days
    for m, ln in enumerate(lengths):
        if n < ln:
            return n + 1, m, by
        n -= ln
    return n + 1, 11, by


def parse_date(text):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    sys.exit(f"Cannot read date '{text}'. Use YYYY-MM-DD (or DD/MM/YYYY, day first).")


def parse_date(text, _inner=parse_date):
    d = _inner(str(text).translate(EN_DIG).strip())
    if not 1800 <= d.year <= 2200:
        sys.exit(f"The year {d.year} is outside the range this tool handles (1800-2200).")
    return d


def add_months(d, months):
    y, m = divmod(d.month - 1 + months, 12)
    y += d.year; m += 1
    last = [31, 29 if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0) else 28,
            31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return datetime.date(y, m, min(d.day, last))


def day_note(d):
    wd = d.weekday()
    if wd in (4, 5):
        prev = d - datetime.timedelta(days=wd - 3)
        nxt = d + datetime.timedelta(days=6 - wd)
        return (f"  NOTE: {d:%A} is a weekly holiday in Bangladesh; offices are "
                f"closed. Last working day before: {prev:%A %d %B %Y}; next "
                f"working day: {nxt:%A %d %B %Y}. Public holidays are not checked.")
    return "  Public holidays are not checked."



EN_DIG = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
LIMIT = 10 ** 15
UNIT_ALIASES = {
    "decimals": "decimal", "শতাংশ": "decimal", "শতক": "decimal", "ডেসিমেল": "decimal",
    "acres": "acre", "একর": "acre", "kathas": "katha", "কাঠা": "katha", "katah": "katha",
    "bighas": "bigha", "বিঘা": "bigha", "ছটাক": "chhatak", "chatak": "chhatak",
    "sq_ft": "sqft", "sq.ft": "sqft", "squarefeet": "sqft", "বর্গফুট": "sqft",
    "অযুতাংশ": "ajutangsho", "হেক্টর": "hectare", "গজ": "gaj",
}


def frac(text, what="number", allow_negative=False):
    """Number or fraction from user input: commas, Bengali digits and
    '18 lakh' / '2.5 crore' are accepted; anything else ends with a message."""
    raw = str(text)
    t = raw.translate(EN_DIG).replace(",", "").strip().lower()
    mult = F(1)
    m = re.fullmatch(r"(.+?)\s*(lakh|lac|lacs|lakhs|লক্ষ|লাখ|crore|crores|কোটি|hazar|thousand|হাজার)", t)
    if m:
        t = m.group(1).strip()
        mult = {"l": F(100000), "ল": F(100000), "c": F(10 ** 7), "ক": F(10 ** 7),
                "h": F(1000), "t": F(1000), "হ": F(1000)}[m.group(2)[0]]
    if not re.fullmatch(r"-?\d*\.?\d+(\s*/\s*\d+)?|-?\d+\.", t):
        sys.exit(f"Cannot read {what}: '{raw}'. Use a plain number or fraction, "
                 "e.g. 1800000, 18,00,000, 18 lakh, 16.5 or 9/13.")
    try:
        x = F(t.replace(" ", "")) * mult
    except (ValueError, ZeroDivisionError):
        sys.exit(f"Cannot read {what}: '{raw}' (division by zero or malformed).")
    if abs(x) > LIMIT:
        sys.exit(f"The {what} '{raw}' is too large to be a land or money figure.")
    if x < 0 and not allow_negative:
        sys.exit(f"The {what} cannot be negative: '{raw}'.")
    return x


def units_with(defines):
    u = dict(UNITS)
    for d in defines or []:
        name, _, val = d.partition("=")
        if not val:
            sys.exit("--define needs name=decimals, e.g. kani=40")
        v = frac(val, "--define value")
        if v <= 0:
            sys.exit("--define: the unit must be worth more than 0 decimals.")
        u[name.strip().lower()] = v
    return u


def fmt(x, places=4):
    return f"{float(x):,.{places}f}".rstrip("0").rstrip(".")


def cmd_convert(a):
    u = units_with(a.define)
    if a.unit not in u:
        sys.exit(f"Unknown unit '{a.unit}'. Known: {', '.join(sorted(u))}. "
                 "For a local unit use --define name=decimals.")
    dec = frac(a.value) * u[a.unit]
    targets = [a.to] if a.to else SHOW
    print(f"{a.value} {a.unit} =")
    for t in targets:
        if t not in u:
            sys.exit(f"Unknown unit '{t}'.")
        print(f"  {fmt(dec / u[t])} {t}")
    if (a.unit in ("katha", "bigha", "chhatak") or not a.to
            or a.to in ("katha", "bigha", "chhatak")):
        print("Note: katha and bigha use the record standard, 1 bigha = 33 "
              "decimals = 20 katha, so 1 katha = 1.65 decimals = 718.74 sq ft "
              "(often quoted as 720 sq ft). Local values differ in some districts.")


def cmd_share(a):
    area, fr = frac(a.area, "area"), frac(a.fraction, "fraction")
    if fr > 1:
        sys.exit(f"A share cannot be more than the whole: {a.fraction}.")
    part = area * fr
    print(f"Share {fr} of {fmt(area)} decimals = {fmt(part)} decimals "
          f"(exact {part.numerator}/{part.denominator})")
    print(f"  = {fmt(part * SQFT_PER_DEC, 2)} sq ft = {fmt(part / UNITS['katha'])} katha")
    print(f"Remainder: {fmt(area - part)} decimals")
    if a.rate:
        rate = frac(a.rate)
        print(f"Value at {fmt(rate, 2)} per decimal: {fmt(part * rate, 2)} taka")


def cmd_ana(a):
    fr = (F(a.ana, 16) + F(a.gonda, 320) + F(a.kora, 1280) +
          F(a.kranti, 3840) + F(a.til, 76800))
    print(f"{a.ana} ana {a.gonda} gonda {a.kora} kora {a.kranti} kranti "
          f"{a.til} til = {fr} of the whole ({float(fr) * 100:.4f}%)")
    print("(16 ana = whole; 1 ana = 20 gonda; 1 gonda = 4 kora; "
          "1 kora = 3 kranti; 1 kranti = 20 til)")
    if fr > 1:
        print("WARNING: more than the whole (16 ana).")
    if a.area:
        area = frac(a.area)
        print(f"Of {fmt(area)} decimals: {fmt(area * fr)} decimals")


def cmd_price(a):
    area, rate = frac(a.area, "area"), frac(a.rate, "rate")
    total = area * rate
    if total == 0:
        sys.exit("Area and rate must both be more than zero.")
    print(f"{fmt(area)} decimals x {fmt(rate, 2)} = {fmt(total, 2)} taka")
    print(f"  মোট মূল্য: {bn_money(total)}")
    if a.stated_total:
        st = frac(a.stated_total)
        print("Stated total " + ("MATCHES" if st == total else
              f"DIFFERS by {fmt(st - total, 2)} taka") + f" ({fmt(st, 2)})")
    if a.paid:
        paid = frac(a.paid)
        print(f"Paid {fmt(paid, 2)} = {float(paid / total) * 100:.2f}% of price; "
              f"balance {fmt(total - paid, 2)} taka")
        print(f"  পরিশোধিত: {bn_money(paid)}; অবশিষ্ট: {bn_money(total - paid)}")


def cmd_deadline(a):
    start = parse_date(a.date)
    if not (a.days or a.months or a.years):
        sys.exit("Give a number of days, or --months / --years.")
    if abs(a.days) > 36500 or abs(a.months) > 1200 or abs(a.years) > 100:
        sys.exit("That period is too long: give at most 100 years.")
    end = start
    if a.years:
        end = add_months(end, 12 * a.years)
    if a.months:
        end = add_months(end, a.months)
    if a.days:
        end = end + datetime.timedelta(days=a.days)
    span = ", ".join(x for x in [f"{a.years} year(s)" if a.years else "",
                                 f"{a.months} month(s)" if a.months else "",
                                 f"{a.days} day(s)" if a.days else ""] if x)
    bd, bm, by = to_bangla_date(end)
    print(f"{span} from {start:%d %B %Y} ({start:%A}) is "
          f"{end:%d %B %Y} ({end:%A})")
    print(f"  In Bengali: {end:%d/%m/%Y}".translate(BN_DIG) +
          f" ইং, {str(bd).translate(BN_DIG)} {BN_MONTHS[bm]} {str(by).translate(BN_DIG)} বঙ্গাব্দ")
    print(day_note(end))
    print("  Counting starts the day after the start date; months run to the "
          "same day of the month. Check how the law or contract in question "
          "counts, and file or pay before the last day, not on it.")


def cmd_bndate(a):
    d = parse_date(a.date)
    bd, bm, by = to_bangla_date(d)
    print(f"{d:%d %B %Y} ({d:%A}) = {str(bd).translate(BN_DIG)} {BN_MONTHS[bm]} "
          f"{str(by).translate(BN_DIG)} বঙ্গাব্দ, {BN_DAYS[d.weekday()]}")
    print(f"  ইংরেজি {d:%d/%m/%Y}".translate(BN_DIG) + " তারিখ")
    if d < datetime.date(2019, 10, 17):
        print("  CAUTION: before the 2019 calendar revision the day of the month "
              "could differ by one or two, and old deeds follow the almanac in "
              "use then. Trust the date written on the document; use this only "
              "for the year and approximate month.")
    else:
        print("  Official Bangladesh calendar (2019 revision). Some websites and "
              "almanacs differ by a day; confirm before it goes into a deed.")


def cmd_words(a):
    for v in a.values:
        x = frac(v, "number")
        if x.denominator == 1:
            n = int(x)
            print(f"{v} = {lakh_group(n).translate(BN_DIG)} = {bn_words(n)}")
            print(f"  as money: {bn_money(n)} মাত্র")
        else:
            whole, dec = str(float(x)).split(".")
            digits = " ".join(BN_1_99[int(c)] for c in dec)
            print(f"{v} = {str(float(x)).translate(BN_DIG)} = "
                  f"{bn_words(int(whole))} দশমিক {digits}")


def cmd_sum(a):
    vals = [frac(v) for v in a.values]
    total = sum(vals, F(0))
    print(" + ".join(fmt(v) for v in vals) + f" = {fmt(total)}")
    if a.expect:
        e = frac(a.expect)
        print("Matches the stated total." if e == total else
              f"DIFFERS from stated total {fmt(e)} by {fmt(total - e)}")


def cmd_preempt(a):
    import math
    price = frac(a.price, "price")
    if price == 0:
        sys.exit("The price must be more than zero.")
    deed = parse_date(a.deed_date) if a.deed_date else None
    reg = parse_date(a.registration_date) if a.registration_date else deed
    deed = deed or reg
    filing = parse_date(a.filing_date) if a.filing_date else None
    know = parse_date(a.knowledge_date) if a.knowledge_date else None
    taka = lambda x: f"{lakh_group(math.ceil(float(x))):>14}"
    if a.law == "sat":
        comp = price * F(25, 100)
        interest, days = F(0), None
        if deed and filing:
            days = (filing - deed).days
            if days < 0:
                sys.exit("Filing date is before the deed date.")
            interest = price * F(8, 100) * F(days, 365)
        print("Pre-emption deposit, State Acquisition and Tenancy Act s.96 "
              "(agricultural land, co-sharer by inheritance)")
        print(f"  Consideration in the deed      {taka(price)}")
        print(f"  Compensation 25%               {taka(comp)}")
        if days is None:
            print("  Simple interest 8% a year      (give --deed-date and --filing-date)")
        else:
            print(f"  Simple interest 8% x {days} days   {taka(interest)}")
        print(f"  Total to deposit with filing   {taka(price + comp + interest)}  (rounded up to whole taka)")
        if deed:
            print(f"  Interest runs from the date of the deed and grows by about "
                  f"{lakh_group(round(float(price * F(8, 100) / 365)))} taka a day.")
            outer = add_months(reg, 36)
            print(f"  Outer limit: three years from registration ({reg:%d %B %Y}), "
                  f"about {outer:%d %B %Y} ({outer:%A})."
                  + ("" if a.registration_date else " Give --registration-date "
                     "if the deed was registered on a later day than it was signed."))
            if outer.weekday() in (4, 5):
                print(day_note(outer))
            if filing and filing > outer:
                print("  WARNING: the filing date is past the three-year limit.")
        months = 2
    else:
        comp = price * F(5, 100)
        print("Pre-emption deposit, Non-Agricultural Tenancy Act s.24")
        print(f"  Consideration                  {taka(price)}")
        print(f"  Compensation 5%                {taka(comp)}")
        print(f"  Total to deposit with filing   {taka(price + comp)}")
        months = 4
    if know:
        last = add_months(know, months)
        print(f"  Time limit: {months} months from notice or knowledge "
              f"({know:%d %B %Y}) ends about {last:%d %B %Y} ({last:%A}).")
        print(day_note(last))
        if filing and filing > last:
            print("  WARNING: the filing date is after that limit.")
    else:
        print(f"  Time limit: {months} months from service of notice or from "
              "knowledge of the sale (give --knowledge-date for the date).")
    if a.law == "sat":
        print("  Not available for homestead land under s.96. Interest here is "
              "counted on a 365-day year from the day after the deed date; the "
              "court may count differently.")
    print("  Court fees and the advocate's fee are extra. Have an advocate "
          "confirm the last date and the exact deposit before filing; file "
          "well before the limit.")


def cmd_regcost(a):
    value = frac(a.value, "deed value")
    if value == 0:
        sys.exit("The deed value must be more than zero.")
    rows = [("Stamp duty", a.stamp), ("Registration fee", a.regfee),
            ("Local government tax", a.local), ("Tax at source", a.source),
            ("VAT", a.vat)]
    if all(r is None for _, r in rows) and not a.fixed:
        sys.exit("Give at least one rate (--stamp, --regfee, --local, --source, "
                 "--vat as percentages) or --fixed. This tool only multiplies "
                 "rates you supply; see references/registration-and-costs.md.")
    money = lambda x: lakh_group(round(float(x)))
    total = F(0)
    print(f"Deed value {money(value)} taka")
    for label, rate in rows:
        if rate is None:
            if label != "VAT":
                print(f"  {label:<22} rate not given: look it up")
            continue
        r = frac(rate, label + " rate")
        if r > 100:
            sys.exit(f"{label}: a rate is a percentage between 0 and 100, got {rate}.")
        amt = value * r / 100
        total += amt
        print(f"  {label:<22} {rate:>5}%  {money(amt):>14}")
    fixed = frac(a.fixed, "fixed fees") if a.fixed else F(0)
    if fixed:
        total += fixed
        print(f"  {'Fixed fees':<22}         {money(fixed):>14}")
    print(f"  {'TOTAL':<22}         {money(total):>14}  "
          f"({float(total / value) * 100:.2f}% of value)")
    print("VAT applies only to some transfers (for example by a developer); "
          "none is added unless --vat is given.")
    print("Rates differ by sub-registry, mouza, class of land and year, and "
          "tax at source may be a minimum per katha or decimal. This only "
          "multiplies the rates supplied: state where and when you got them.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("convert"); c.add_argument("value"); c.add_argument("unit")
    c.add_argument("--to"); c.add_argument("--define", action="append")
    c.set_defaults(fn=cmd_convert)
    s = sub.add_parser("share"); s.add_argument("area", help="in decimals")
    s.add_argument("--fraction", required=True); s.add_argument("--rate")
    s.set_defaults(fn=cmd_share)
    n = sub.add_parser("ana")
    for k in ("ana", "gonda", "kora", "kranti", "til"):
        n.add_argument(f"--{k}", type=int, default=0)
    n.add_argument("--area"); n.set_defaults(fn=cmd_ana)
    p = sub.add_parser("price"); p.add_argument("--area", required=True)
    p.add_argument("--rate", required=True); p.add_argument("--paid")
    p.add_argument("--stated-total"); p.set_defaults(fn=cmd_price)
    d = sub.add_parser("deadline"); d.add_argument("date")
    d.add_argument("days", type=int, nargs="?", default=0)
    d.add_argument("--months", type=int, default=0)
    d.add_argument("--years", type=int, default=0); d.set_defaults(fn=cmd_deadline)
    bd = sub.add_parser("bndate"); bd.add_argument("date"); bd.set_defaults(fn=cmd_bndate)
    w = sub.add_parser("words"); w.add_argument("values", nargs="+"); w.set_defaults(fn=cmd_words)
    m = sub.add_parser("sum"); m.add_argument("values", nargs="+")
    m.add_argument("--expect"); m.set_defaults(fn=cmd_sum)
    q = sub.add_parser("preempt"); q.add_argument("--price", required=True)
    q.add_argument("--law", choices=["sat", "nat"], default="sat")
    q.add_argument("--deed-date"); q.add_argument("--filing-date")
    q.add_argument("--registration-date")
    q.add_argument("--knowledge-date")
    q.set_defaults(fn=cmd_preempt)
    g = sub.add_parser("regcost"); g.add_argument("--value", required=True)
    for k in ("stamp", "regfee", "local", "source", "vat"):
        g.add_argument(f"--{k}")
    g.add_argument("--fixed", help="total of small fixed fees in taka")
    g.set_defaults(fn=cmd_regcost)
    a = ap.parse_args()
    for k in ("unit", "to"):
        if getattr(a, k, None):
            v = getattr(a, k).lower().replace(" ", "_")
            setattr(a, k, UNIT_ALIASES.get(v, v))
    try:
        a.fn(a)
    except (OverflowError, RecursionError, ValueError, ZeroDivisionError,
            ArithmeticError, OSError) as e:
        sys.exit(f"Input problem: {type(e).__name__}: {e}. Check the numbers "
                 "and dates given (see --help).")


if __name__ == "__main__":
    main()
