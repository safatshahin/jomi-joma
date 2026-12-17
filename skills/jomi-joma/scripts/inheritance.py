#!/usr/bin/env python3
"""Inheritance share calculator for Bangladesh land (exact fractions).

Laws supported
  muslim     Sunni Hanafi faraid as applied in Bangladesh, including
             section 4 of the Muslim Family Laws Ordinance 1961
             (children of a predeceased son or daughter take that child's share).
  christian  Succession Act 1925, intestate rules for the common cases.
  shia       Ithna Ashari (Twelver): spouse, parents, children and
             brothers/sisters, with no awl, Shia radd and MFLO s.4.
  hindu      Dayabhaga order for a male owner's estate: sons, widow and
             predeceased son's widow (limited estates), daughters by status,
             daughter's sons, father, mother, brothers, brother's sons.
  custom     You supply the fractions; the script only does the arithmetic.

It also handles successive deaths (an heir who died after the owner passes
his or her share on to his or her own heirs), totals each living person's
fraction, and converts fractions into land area and money.

Usage
  inheritance.py family.json
  inheritance.py --quick "wife=1,son=2,daughter=3" --area 33 --unit decimal
  inheritance.py family.json --json

family.json
  {
    "law": "muslim",
    "estate": {"label": "Dag 327+328", "area_decimals": 4.82,
               "price_per_decimal": 800000},
    "propositus": "Owner name",
    "heirs": [
      {"name": "A", "relation": "son"},
      {"name": "B", "relation": "son", "status": "died_after",
       "heirs": [{"name": "B wife", "relation": "wife"},
                 {"name": "B son", "relation": "son"}]},
      {"name": "C", "relation": "daughter", "status": "died_before",
       "heirs": [{"name": "C son", "relation": "son"}]}
    ]
  }

status: "alive" (default) | "died_after" (after the person above) |
        "died_before" (before the person above)
Every "heirs" list is written relative to the dead person it sits under:
"wife" is that dead person's wife, "mother" that dead person's mother.
A person who inherits by more than one route and has since died (for example
a widow who also inherited from a son) needs her own heirs written only once;
elsewhere list her by the same name with "status": "died_after".

This is arithmetic, not a legal opinion. Shares depend on facts (who was
alive when, marriages, religion, sect, wills, gifts made in life) that only
the family and their documents can establish.
"""
import argparse
import json
import sys
from fractions import Fraction as F

# --------------------------------------------------------------------------
# Bengali wording for the calculation notes. Every note the calculator can
# emit has an entry here; tests/test_scripts.py fails if one is missing.
# {name}, {owner}: people; {frac}: a fraction; {rel}, {label}, {label2}: kinds
# of heir.
# --------------------------------------------------------------------------
BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
REL_BN = {
    "husband": "স্বামী", "wife": "স্ত্রী", "father": "পিতা", "mother": "মাতা",
    "son": "পুত্র", "daughter": "কন্যা",
    "paternal_grandfather": "দাদা", "maternal_grandmother": "নানি",
    "paternal_grandmother": "দাদি", "full_brother": "সহোদর ভাই",
    "full_sister": "সহোদর বোন", "consanguine_brother": "বৈমাত্রেয় ভাই",
    "consanguine_sister": "বৈমাত্রেয় বোন", "uterine_brother": "বৈপিত্রেয় ভাই",
    "uterine_sister": "বৈপিত্রেয় বোন", "full_brothers_son": "ভাইয়ের পুত্র",
    "consanguine_brothers_son": "বৈমাত্রেয় ভাইয়ের পুত্র",
    "full_paternal_uncle": "চাচা", "consanguine_paternal_uncle": "বৈমাত্রেয় চাচা",
    "full_paternal_uncles_son": "চাচাতো ভাই",
    "consanguine_paternal_uncles_son": "বৈমাত্রেয় চাচার পুত্র",
    "daughters_son": "দৌহিত্র", "daughter_unmarried": "কন্যা (অবিবাহিতা)",
    "daughter_married": "কন্যা (বিবাহিতা)", "daughter_sonless": "কন্যা (পুত্রহীনা)",
}
LABEL_BN = dict(REL_BN, **{
    "sons and daughters": "পুত্র ও কন্যাগণ",
    "father/grandfather": "পিতা/দাদা",
    "full brothers and sisters": "সহোদর ভাই-বোনেরা",
    "full sisters with daughters": "কন্যার সাথে সহোদর বোনেরা",
    "consanguine brothers and sisters": "বৈমাত্রেয় ভাই-বোনেরা",
    "consanguine sisters with daughters": "কন্যার সাথে বৈমাত্রেয় বোনেরা",
    "daughter's sons (equally, per head)": "দৌহিত্ররা (মাথাপিছু সমান ভাগে)",
    "full brothers": "সহোদর ভাইয়েরা",
    "half-brothers by the same father": "বৈমাত্রেয় ভাইয়েরা",
    "full brother's sons": "সহোদর ভাইয়ের পুত্ররা",
    "half-brother's sons": "বৈমাত্রেয় ভাইয়ের পুত্ররা",
})
SHIA_CAUTION = ("Shia (Ithna Ashari) shares here are an outline: grandparents, "
                "class III relatives and some special rules are not handled. A "
                "Shia scholar or advocate must confirm.")
HINDU_CAUTION = ("Hindu shares are an outline under Dayabhaga law as applied "
                 "in Bangladesh: joint family property, disqualifications, "
                 "wills and custom are not handled. An advocate must confirm.")
HINDU_LIMITED = ("takes as a LIMITED (life) estate: she may enjoy it and sell "
                 "only for legal necessity, and on her death it returns to the "
                 "last male owner's heirs, not her own.")
_LIMITED_BN = ("সীমিত (জীবনস্বত্ব) অধিকারে পান: তিনি ভোগদখল করতে পারবেন এবং কেবল "
               "আইনসঙ্গত প্রয়োজনে বিক্রয় করতে পারবেন; তাঁর মৃত্যুর পর সম্পত্তি তাঁর নিজের "
               "ওয়ারিশদের কাছে নয়, শেষ পুরুষ মালিকের ওয়ারিশদের কাছে ফিরে যায়।")
NOTE_BN = [
    (SHIA_CAUTION,
     "শিয়া (ইসনা আশারি) অংশের এই হিসাব একটি রূপরেখা: দাদা-দাদি-নানা-নানি, তৃতীয় "
     "শ্রেণির আত্মীয় এবং কিছু বিশেষ নিয়ম এখানে ধরা হয়নি। একজন শিয়া আলেম বা আইনজীবীর "
     "দ্বারা নিশ্চিত করে নিতে হবে।"),
    ("Paternal grandfather is excluded by the father.",
     "পিতা জীবিত থাকায় দাদা অংশ পান না।"),
    ("Paternal grandmother is excluded by the father.",
     "পিতা জীবিত থাকায় দাদি অংশ পান না।"),
    ("Grandmothers are excluded by the mother.",
     "মাতা জীবিত থাকায় দাদি/নানি অংশ পান না।"),
    ("Brothers and sisters are excluded by a son, father or (Hanafi view) "
     "paternal grandfather.",
     "পুত্র, পিতা অথবা (হানাফি মতে) দাদা থাকায় ভাই-বোনেরা অংশ পান না।"),
    ("Uterine (same mother) brothers/sisters are excluded by a child, father "
     "or paternal grandfather.",
     "সন্তান, পিতা বা দাদা থাকায় বৈপিত্রেয় (একই মায়ের) ভাই-বোনেরা অংশ পান না।"),
    ("Consanguine sisters are excluded by full brothers / full sisters taking "
     "the residue.",
     "সহোদর ভাই/বোনেরা অবশিষ্টাংশ পাওয়ায় বৈমাত্রেয় বোনেরা অংশ পান না।"),
    ("Consanguine sisters are excluded: two or more full sisters already "
     "take 2/3.",
     "বৈমাত্রেয় বোনেরা অংশ পান না: দুই বা ততোধিক সহোদর বোন আগেই ২/৩ পান।"),
    ("Mother is reduced to 1/6 because the deceased left two or more "
     "brothers/sisters.",
     "মৃত ব্যক্তির দুই বা ততোধিক ভাই-বোন থাকায় মাতার অংশ কমে ১/৬ হয়েছে।"),
    ("Mother takes 1/3 of what remains after the spouse (the spouse + both "
     "parents case).",
     "স্বামী/স্ত্রীর অংশ বাদ দিয়ে অবশিষ্টের ১/৩ মাতা পান (স্বামী/স্ত্রী ও পিতা-মাতা "
     "উভয়ে থাকার ক্ষেত্র)।"),
    ("Fixed shares add up to {frac} (more than the estate), so every share is "
     "reduced proportionally (awl).",
     "নির্ধারিত অংশগুলোর যোগফল {frac} হয়, যা সম্পূর্ণ সম্পত্তির চেয়ে বেশি; তাই "
     "প্রত্যেকের অংশ আনুপাতিক হারে কমানো হয়েছে (আউল)।"),
    ("'{label2}' take no residue because '{label}' come first.",
     "'{label}' অগ্রাধিকার পাওয়ায় '{label2}' অবশিষ্টাংশ পান না।"),
    ("No residuary heir: the remaining {frac} returns to the sharers other "
     "than the spouse (radd).",
     "কোনো অবশিষ্টভোগী (আসাবা) ওয়ারিশ নেই: অবশিষ্ট {frac} স্বামী/স্ত্রী ব্যতীত অন্য "
     "অংশীদারদের মধ্যে ফিরে যায় (রদ্দ)।"),
    ("Spouse is the only heir and takes the whole estate (by return, as "
     "applied by Bangladeshi courts). Confirm no distant relative exists.",
     "স্বামী/স্ত্রীই একমাত্র ওয়ারিশ এবং সম্পূর্ণ সম্পত্তি পান (রদ্দ নীতিতে, বাংলাদেশের "
     "আদালত যেভাবে প্রয়োগ করে)। কোনো দূরবর্তী আত্মীয় নেই তা নিশ্চিত করুন।"),
    ("Fixed shares use up the whole estate; residuary heirs take nothing.",
     "নির্ধারিত অংশেই সম্পূর্ণ সম্পত্তি শেষ হয়ে যায়; অবশিষ্টভোগী (আসাবা) ওয়ারিশরা "
     "কিছু পান না।"),
    ("Succession Act 1925: spouse 1/3, lineal descendants 2/3 in equal shares "
     "(sons and daughters alike).",
     "উত্তরাধিকার আইন ১৯২৫: স্বামী/স্ত্রী ১/৩ এবং সন্তানেরা ২/৩ সমান ভাগে পান "
     "(পুত্র ও কন্যা সমান)।"),
    ("No lineal descendants: father takes the kindred's portion; spouse (if "
     "any) takes 1/2.",
     "সন্তান-সন্ততি নেই: আত্মীয়দের অংশ পিতা পান; স্বামী/স্ত্রী (থাকলে) ১/২ পান।"),
    ("No lineal descendants or father: mother, brothers and sisters share the "
     "kindred's portion equally; spouse (if any) takes 1/2. Children of dead "
     "siblings are not handled here.",
     "সন্তান-সন্ততি ও পিতা নেই: মাতা ও ভাই-বোনেরা আত্মীয়দের অংশ সমান ভাগে পান; "
     "স্বামী/স্ত্রী (থাকলে) ১/২ পান। মৃত ভাই-বোনের সন্তানদের হিসাব এখানে ধরা হয়নি।"),
    ("Spouse is the only heir listed and takes all.",
     "তালিকায় স্বামী/স্ত্রীই একমাত্র ওয়ারিশ, তিনি সম্পূর্ণ সম্পত্তি পান।"),
    ("Shia rule to confirm: a widow who has no child by the deceased "
     "traditionally takes no share in land itself (only in movables and the "
     "value of buildings and trees). This script gives her the ordinary "
     "fraction.",
     "শিয়া আইনের যে নিয়ম নিশ্চিত করে নিতে হবে: মৃত ব্যক্তির ঔরসে সন্তান নেই এমন "
     "বিধবা প্রচলিত মতে জমিতে অংশ পান না (কেবল অস্থাবর সম্পত্তি এবং ঘর ও গাছের "
     "মূল্যে পান)। এই হিসাবে তাঁকে সাধারণ অংশই দেওয়া হয়েছে।"),
    ("Brothers, sisters and remoter relatives are excluded by parents or "
     "children (Shia class I excludes class II and III).",
     "পিতা-মাতা বা সন্তান থাকায় ভাই-বোন ও দূরবর্তী আত্মীয়রা অংশ পান না (শিয়া আইনে "
     "প্রথম শ্রেণি দ্বিতীয় ও তৃতীয় শ্রেণিকে বাদ দেয়)।"),
    ("Shares exceed the estate: Shia law does not reduce everyone (no awl); "
     "the shortfall falls on the daughter(s).",
     "অংশগুলোর যোগফল সম্পত্তির চেয়ে বেশি: শিয়া আইনে সবার অংশ কমানো হয় না (আউল "
     "নেই); ঘাটতি কন্যার/কন্যাদের অংশ থেকে কমে।"),
    ("Mother takes no part of the surplus because the deceased left brothers "
     "or sisters and the father is alive.",
     "মৃত ব্যক্তির ভাই বা বোন থাকায় এবং পিতা জীবিত থাকায় মাতা উদ্বৃত্ত অংশের কিছু "
     "পান না।"),
    ("Surplus of {frac} returns (radd) to the daughter(s) and parents in "
     "proportion; the spouse does not share in it.",
     "উদ্বৃত্ত {frac} আনুপাতিক হারে কন্যা ও পিতা-মাতার কাছে ফিরে যায় (রদ্দ); "
     "স্বামী/স্ত্রী এতে অংশ পান না।"),
    ("Mother is reduced to 1/6: the father is alive and the deceased left two "
     "brothers, or one brother and two sisters, or four sisters (full or "
     "consanguine).",
     "মাতার অংশ কমে ১/৬ হয়েছে: পিতা জীবিত এবং মৃত ব্যক্তির দুই ভাই, অথবা এক ভাই ও "
     "দুই বোন, অথবা চার বোন (সহোদর বা বৈমাত্রেয়) রয়েছেন।"),
    ("Consanguine brothers and sisters are excluded by full ones.",
     "সহোদর ভাই-বোন থাকায় বৈমাত্রেয় ভাই-বোনেরা অংশ পান না।"),
    ("Shares exceed the estate: no awl in Shia law; the shortfall falls on "
     "the full (or consanguine) sister(s).",
     "অংশগুলোর যোগফল সম্পত্তির চেয়ে বেশি: শিয়া আইনে আউল নেই; ঘাটতি সহোদর (অথবা "
     "বৈমাত্রেয়) বোনের/বোনদের অংশ থেকে কমে।"),
    ("The surplus returns to the full (or consanguine) sister(s), not to "
     "uterine siblings or the spouse.",
     "উদ্বৃত্ত অংশ সহোদর (অথবা বৈমাত্রেয়) বোনের/বোনদের কাছে ফিরে যায়; বৈপিত্রেয় "
     "ভাই-বোন বা স্বামী/স্ত্রী তা পান না।"),
    ("Spouse is the only heir listed. A husband takes the whole; for a widow "
     "the classical Shia rule gives 1/4 and the rest elsewhere, though courts "
     "have let her take all. Confirm.",
     "তালিকায় স্বামী/স্ত্রীই একমাত্র ওয়ারিশ। স্বামী সম্পূর্ণ পান; বিধবার ক্ষেত্রে প্রাচীন "
     "শিয়া মতে তিনি ১/৪ পান ও বাকিটা অন্যত্র যায়, তবে আদালত তাঁকে সম্পূর্ণ নিতে "
     "দিয়েছেন। নিশ্চিত করে নিন।"),
    ("Widow takes a share equal to one son's (Hindu Women's Rights to "
     "Property Act 1937, s.3) and " + HINDU_LIMITED,
     "বিধবা স্ত্রী এক পুত্রের সমান অংশ পান (হিন্দু নারীর সম্পত্তির অধিকার আইন ১৯৩৭, "
     "ধারা ৩) এবং তা " + _LIMITED_BN),
    ("A daughter " + HINDU_LIMITED, "কন্যা " + _LIMITED_BN),
    ("The mother " + HINDU_LIMITED, "মাতা " + _LIMITED_BN),
    (HINDU_CAUTION,
     "হিন্দু অংশের এই হিসাব বাংলাদেশে প্রযোজ্য দায়ভাগ আইনের একটি রূপরেখা মাত্র: যৌথ "
     "পরিবারের সম্পত্তি, অযোগ্যতা, উইল ও প্রথা এখানে ধরা হয়নি। একজন আইনজীবীর দ্বারা "
     "নিশ্চিত করে নিতে হবে।"),
    ("Daughters take nothing while a son, a predeceased son's line or the "
     "widow survives.",
     "পুত্র, পূর্বে মৃত পুত্রের বংশধর অথবা বিধবা স্ত্রী জীবিত থাকলে কন্যারা কিছু পান না।"),
    ("Other relatives listed are excluded by the sons and widow.",
     "পুত্র ও বিধবা স্ত্রী থাকায় তালিকার অন্য আত্মীয়রা অংশ পান না।"),
    ("Unmarried daughters take first; married daughters wait.",
     "অবিবাহিতা কন্যারা আগে পান; বিবাহিতা কন্যারা পরে।"),
    ("A daughter who is sonless and past child-bearing, or a sonless widow, "
     "is excluded under the traditional rule.",
     "পুত্রহীনা ও সন্তান ধারণের বয়স পেরোনো কন্যা, অথবা পুত্রহীনা বিধবা কন্যা প্রচলিত "
     "নিয়মে অংশ পান না।"),
    ("Daughters entered without a status are treated as married daughters "
     "who have or may have sons. Use daughter_unmarried / daughter_married / "
     "daughter_sonless to be exact.",
     "যে কন্যাদের অবস্থা উল্লেখ করা হয়নি তাঁদের পুত্র আছে বা হতে পারে এমন বিবাহিতা "
     "কন্যা ধরা হয়েছে। সঠিক হিসাবের জন্য daughter_unmarried / daughter_married / "
     "daughter_sonless ব্যবহার করুন।"),
    ("The only daughters listed are excluded under the traditional rule; the "
     "estate passes to the next heir.",
     "তালিকার কন্যারা প্রচলিত নিয়মে অংশ পান না; সম্পত্তি পরবর্তী ওয়ারিশের কাছে যায়।"),
    ("No son, widow or eligible daughter: the estate goes to the {label}.",
     "পুত্র, বিধবা স্ত্রী বা যোগ্য কন্যা নেই: সম্পত্তি {label} পান।"),
    ("{name} ({rel}) has since died: her limited estate returns to {owner}'s "
     "heirs, so the shares are worked out as if she were not there. Confirm "
     "who the heirs were at her death.",
     "{name} ({rel}) পরে মারা গেছেন: তাঁর সীমিত স্বত্ব {owner} এর ওয়ারিশদের কাছে "
     "ফিরে যায়, তাই তাঁকে বাদ দিয়ে অংশ হিসাব করা হয়েছে। তাঁর মৃত্যুর সময় কারা ওয়ারিশ "
     "ছিলেন তা নিশ্চিত করুন।"),
    ("{name} died before {owner} leaving no living child: no share.",
     "{name} {owner} এর আগে মারা গেছেন এবং কোনো জীবিত সন্তান রেখে যাননি: অংশ নেই।"),
    ("{name} (predeceased daughter): not handled in Hindu mode.",
     "{name} (পূর্বে মৃত কন্যা): হিন্দু হিসাবে এটি ধরা হয়নি।"),
    ("{name} died before {owner}: only {name}'s children take (spouse and "
     "others listed under them get nothing from this estate).",
     "{name} {owner} এর আগে মারা গেছেন: কেবল {name} এর সন্তানেরা পান (তাঁর "
     "স্বামী/স্ত্রী ও অন্যরা এই সম্পত্তি থেকে কিছু পান না)।"),
    ("{name} died before {owner}: under MFLO 1961 s.4 {name}'s children take "
     "the share {name} would have taken.",
     "{name} {owner} এর আগে মারা গেছেন: মুসলিম পারিবারিক আইন অধ্যাদেশ ১৯৬১ এর ৪ "
     "ধারা অনুযায়ী {name} জীবিত থাকলে যে অংশ পেতেন তা তাঁর সন্তানেরা পান।"),
    ("{name} died before {owner}: his sons and his widow take his share "
     "equally (the widow as a limited estate, 1937 Act s.3 proviso).",
     "{name} {owner} এর আগে মারা গেছেন: তাঁর পুত্ররা ও বিধবা স্ত্রী তাঁর অংশ সমান "
     "ভাগে পান (বিধবা সীমিত স্বত্বে, ১৯৩৭ সালের আইনের ৩ ধারার শর্ত)।"),
    ("{name} died before {owner}: his sons take his share equally.",
     "{name} {owner} এর আগে মারা গেছেন: তাঁর পুত্ররা তাঁর অংশ সমান ভাগে পান।"),
    ("{name} ({rel}) died before {owner}: not an heir.",
     "{name} ({rel}) {owner} এর আগে মারা গেছেন: ওয়ারিশ নন।"),
    ("No heir of {owner} is listed; that share ({frac}) is unallocated.",
     "{owner} এর কোনো ওয়ারিশ উল্লেখ করা হয়নি; ঐ অংশ ({frac}) অবণ্টিত রয়েছে।"),
    ("{name} has died but no heirs are listed; the share is shown as an "
     "undivided estate.",
     "{name} মারা গেছেন কিন্তু তাঁর ওয়ারিশ উল্লেখ করা হয়নি; অংশটি অবিভক্ত হিসেবে "
     "দেখানো হয়েছে।"),
]


def _compile_notes():
    import re
    out = []
    for en, bn in NOTE_BN:
        seen, pat = set(), re.escape(en)
        for g in ("name", "owner", "frac", "rel", "label2", "label"):
            tok = re.escape("{" + g + "}")
            if tok in pat:
                first = "(?P<%s>.+?)" % g
                pat = pat.replace(tok, first, 1).replace(tok, "(?P=%s)" % g)
        out.append((re.compile(pat, re.S), bn))
    return out


_NOTE_RX = None


def note_bn(text, strict=False):
    """Bengali wording of one calculation note (English if none is known)."""
    global _NOTE_RX
    if _NOTE_RX is None:
        _NOTE_RX = _compile_notes()

    def one(t):
        for rx, bn in _NOTE_RX:
            m = rx.fullmatch(t)
            if m:
                d = m.groupdict()
                if "frac" in d:
                    d["frac"] = d["frac"].translate(BN_DIGITS)
                for k in ("rel", "label", "label2"):
                    if k in d:
                        d[k] = LABEL_BN.get(d[k], d[k].replace("_", " "))
                return bn.format(**d)
        return None

    got = one(text)
    if got is None and ": " in text:      # "<owner>: <rule note>"
        head, _, tail = text.partition(": ")
        sub = one(tail)
        if head == "the deceased owner":
            head = "মৃত মালিক"
        got = f"{head}: {sub}" if sub else None
    if got is None:
        if strict:
            raise KeyError(text)
        return text
    return got


MALE = {"husband", "father", "son", "paternal_grandfather", "full_brother",
        "consanguine_brother", "uterine_brother", "full_brothers_son",
        "consanguine_brothers_son", "full_paternal_uncle",
        "consanguine_paternal_uncle", "full_paternal_uncles_son",
        "consanguine_paternal_uncles_son"}
FEMALE = {"wife", "mother", "daughter", "maternal_grandmother",
          "paternal_grandmother", "full_sister", "consanguine_sister",
          "uterine_sister", "daughter_unmarried", "daughter_married",
          "daughter_sonless"}
DAUGHTER_KINDS = ("daughter_unmarried", "daughter_married", "daughter_sonless")
RELATIONS = MALE | FEMALE
ALIASES = {
    "brother": "full_brother", "sister": "full_sister",
    "grandfather": "paternal_grandfather",
    "half_brother_paternal": "consanguine_brother",
    "half_sister_paternal": "consanguine_sister",
    "half_brother_maternal": "uterine_brother",
    "half_sister_maternal": "uterine_sister",
    "nephew": "full_brothers_son", "uncle": "full_paternal_uncle",
    "cousin": "full_paternal_uncles_son",
    "widow": "wife", "widower": "husband",
    "unmarried_daughter": "daughter_unmarried",
    "married_daughter": "daughter_married",
    "sonless_daughter": "daughter_sonless", "grandson_by_daughter": "daughters_son",
}
LOWER_AGNATES = ["full_brothers_son", "consanguine_brothers_son",
                 "full_paternal_uncle", "consanguine_paternal_uncle",
                 "full_paternal_uncles_son", "consanguine_paternal_uncles_son"]


class InputError(Exception):
    pass


def norm_relation(r):
    r = r.strip().lower().replace(" ", "_").replace("-", "_").replace("'", "")
    r = ALIASES.get(r, r)
    if r not in RELATIONS:
        raise InputError(
            f"Unknown relation '{r}'. Use one of: {', '.join(sorted(RELATIONS))}")
    return r


def split_2_1(males, females, amount):
    """Residue shared so each male takes twice each female."""
    units = 2 * len(males) + len(females)
    out = {}
    for m in males:
        out[m] = amount * F(2, units)
    for f in females:
        out[f] = amount * F(1, units)
    return out


def faraid(people, notes):
    """people: list of (key, relation). Returns {key: Fraction}."""
    by = {}
    for key, rel in people:
        by.setdefault(rel, []).append(key)
    n = lambda r: len(by.get(r, []))

    if n("husband") > 1:
        raise InputError("More than one husband listed.")
    if n("husband") and n("wife"):
        raise InputError("Both husband and wife listed for one deceased.")
    if n("wife") > 4:
        raise InputError("More than four wives listed.")
    for single in ("father", "mother", "paternal_grandfather",
                   "maternal_grandmother", "paternal_grandmother"):
        if n(single) > 1:
            raise InputError(f"More than one {single} listed.")

    S, D = n("son"), n("daughter")
    has_child, has_son = (S + D) > 0, S > 0
    Fa = n("father") > 0
    GF = n("paternal_grandfather") > 0 and not Fa
    if n("paternal_grandfather") and Fa:
        notes.append("Paternal grandfather is excluded by the father.")
    male_asc = Fa or GF
    FB, FS = n("full_brother"), n("full_sister")
    CB, CS = n("consanguine_brother"), n("consanguine_sister")
    UB, US = n("uterine_brother"), n("uterine_sister")
    sib_total = FB + FS + CB + CS + UB + US

    share = {}   # key -> fixed share
    resid = []   # ordered candidates: (label, males, females)

    def give(keys, total):
        for k in keys:
            share[k] = share.get(k, F(0)) + total / len(keys)

    # spouse
    spouse_total = F(0)
    if n("husband"):
        spouse_total = F(1, 4) if has_child else F(1, 2)
        give(by["husband"], spouse_total)
    if n("wife"):
        spouse_total = F(1, 8) if has_child else F(1, 4)
        give(by["wife"], spouse_total)

    # father / grandfather
    asc_key = (by["father"][0] if Fa else
               by["paternal_grandfather"][0] if GF else None)
    if asc_key:
        if has_child:
            share[asc_key] = F(1, 6)
        else:
            share[asc_key] = F(0)

    # mother
    if n("mother"):
        if has_child or sib_total >= 2:
            m = F(1, 6)
            if not has_child:
                notes.append("Mother is reduced to 1/6 because the deceased "
                             "left two or more brothers/sisters.")
        elif Fa and spouse_total > 0:
            m = F(1, 3) * (1 - spouse_total)
            notes.append("Mother takes 1/3 of what remains after the spouse "
                         "(the spouse + both parents case).")
        else:
            m = F(1, 3)
        share[by["mother"][0]] = m
    else:
        gms = list(by.get("maternal_grandmother", []))
        if n("paternal_grandmother"):
            if Fa:
                notes.append("Paternal grandmother is excluded by the father.")
            else:
                gms += by["paternal_grandmother"]
        if gms:
            give(gms, F(1, 6))
    if n("mother") and (n("maternal_grandmother") or n("paternal_grandmother")):
        notes.append("Grandmothers are excluded by the mother.")

    # daughters
    if D and not has_son:
        give(by["daughter"], F(1, 2) if D == 1 else F(2, 3))

    # uterine siblings
    if UB + US:
        if has_child or male_asc:
            notes.append("Uterine (same mother) brothers/sisters are excluded "
                         "by a child, father or paternal grandfather.")
        else:
            ut = by.get("uterine_brother", []) + by.get("uterine_sister", [])
            give(ut, F(1, 6) if len(ut) == 1 else F(1, 3))

    # full and consanguine siblings
    sib_blocked = has_son or male_asc
    if (FB + FS + CB + CS) and sib_blocked:
        notes.append("Brothers and sisters are excluded by a son, father or "
                     "(Hanafi view) paternal grandfather.")
    fs_residuary_with_daughters = False
    if not sib_blocked:
        if FS and not FB:
            if D:
                fs_residuary_with_daughters = True
            else:
                give(by["full_sister"], F(1, 2) if FS == 1 else F(2, 3))
        if CS:
            if FB or fs_residuary_with_daughters:
                notes.append("Consanguine sisters are excluded by full "
                             "brothers / full sisters taking the residue.")
            elif CB:
                pass  # residuary with consanguine brothers
            elif D:
                pass  # residuary with daughters (only if no full sister)
            elif FS == 0:
                give(by["consanguine_sister"], F(1, 2) if CS == 1 else F(2, 3))
            elif FS == 1:
                give(by["consanguine_sister"], F(1, 6))
            else:
                notes.append("Consanguine sisters are excluded: two or more "
                             "full sisters already take 2/3.")

    # residuary order
    if has_son:
        resid.append(("sons and daughters", by["son"], by.get("daughter", [])))
    if asc_key:
        resid.append(("father/grandfather", [asc_key], []))
    if not sib_blocked:
        if FB:
            resid.append(("full brothers and sisters",
                          by["full_brother"], by.get("full_sister", [])))
        if fs_residuary_with_daughters:
            resid.append(("full sisters with daughters", [], by["full_sister"]))
        if CB:
            resid.append(("consanguine brothers and sisters",
                          by["consanguine_brother"],
                          by.get("consanguine_sister", [])))
        if CS and D and not CB and not FB and not FS:
            resid.append(("consanguine sisters with daughters", [],
                          by["consanguine_sister"]))
    if not (has_son or male_asc):
        for rel in LOWER_AGNATES:
            if n(rel):
                resid.append((rel, by[rel], []))

    total = sum(share.values(), F(0))
    result = dict(share)
    if total > 1:
        notes.append(f"Fixed shares add up to {total} (more than the estate), "
                     "so every share is reduced proportionally (awl).")
        result = {k: v / total for k, v in share.items()}
    elif total < 1:
        residue = 1 - total
        if resid:
            label, males, females = resid[0]
            if males or females:
                parts = (split_2_1(males, females, residue) if males else
                         {f: residue / len(females) for f in females})
                for k, v in parts.items():
                    result[k] = result.get(k, F(0)) + v
            for label2, m2, f2 in resid[1:]:
                for k in m2 + f2:
                    result.setdefault(k, F(0))
                if any(k not in share or share[k] == 0 for k in m2 + f2):
                    notes.append(f"'{label2}' take no residue because "
                                 f"'{label}' come first.")
        else:
            spouses = set(by.get("husband", []) + by.get("wife", []))
            others = {k: v for k, v in share.items()
                      if k not in spouses and v > 0}
            if others:
                base = sum(others.values(), F(0))
                for k, v in others.items():
                    result[k] += residue * v / base
                notes.append(f"No residuary heir: the remaining {residue} "
                             "returns to the sharers other than the spouse "
                             "(radd).")
            elif spouses:
                for k in spouses:
                    result[k] += residue / len(spouses)
                notes.append("Spouse is the only heir and takes the whole "
                             "estate (by return, as applied by Bangladeshi "
                             "courts). Confirm no distant relative exists.")
    else:
        if resid and not all(k in share and share[k] > 0
                             for k in resid[0][1] + resid[0][2]):
            notes.append("Fixed shares use up the whole estate; residuary "
                         "heirs take nothing.")

    # everyone listed appears, even with zero
    for key, _ in people:
        result.setdefault(key, F(0))
    return result


def christian(people, notes):
    by = {}
    for key, rel in people:
        by.setdefault(rel, []).append(key)
    n = lambda r: len(by.get(r, []))
    spouse = by.get("husband", []) + by.get("wife", [])
    if len(spouse) > 1:
        raise InputError("More than one spouse listed.")
    kids = by.get("son", []) + by.get("daughter", [])
    res = {k: F(0) for k, _ in people}
    if kids:
        sp = F(1, 3) if spouse else F(0)
        for s in spouse:
            res[s] = sp
        for k in kids:
            res[k] = (1 - sp) / len(kids)
        notes.append("Succession Act 1925: spouse 1/3, lineal descendants "
                     "2/3 in equal shares (sons and daughters alike).")
        return res
    sibs = by.get("full_brother", []) + by.get("full_sister", [])
    kindred_part = F(1, 2) if spouse else F(1)
    if n("father"):
        res[by["father"][0]] = kindred_part
        for s in spouse:
            res[s] = F(1, 2)
        notes.append("No lineal descendants: father takes the kindred's "
                     "portion; spouse (if any) takes 1/2.")
        return res
    kin = by.get("mother", []) + sibs
    if kin:
        for k in kin:
            res[k] = kindred_part / len(kin)
        for s in spouse:
            res[s] = F(1, 2)
        notes.append("No lineal descendants or father: mother, brothers and "
                     "sisters share the kindred's portion equally; spouse "
                     "(if any) takes 1/2. Children of dead siblings are not "
                     "handled here.")
        return res
    if spouse:
        res[spouse[0]] = F(1)
        notes.append("Spouse is the only heir listed and takes all.")
        return res
    raise InputError("Christian mode handles spouse, children, father, mother "
                     "and full brothers/sisters only.")


def shia(people, notes):
    """Ithna Ashari (Twelver Shia): class I in full, class II siblings only."""
    by = {}
    for key, rel in people:
        by.setdefault(rel, []).append(key)
    n = lambda r: len(by.get(r, []))
    if n("husband") > 1 or (n("husband") and n("wife")) or n("wife") > 4:
        raise InputError("Check the spouses listed.")
    res = {k: F(0) for k, _ in people}
    S, D = n("son"), n("daughter")
    Fa, Mo = n("father") > 0, n("mother") > 0
    has_child = S + D > 0
    spouses = by.get("husband", []) + by.get("wife", [])
    sp = F(0)
    if n("husband"):
        sp = F(1, 4) if has_child else F(1, 2)
    elif n("wife"):
        sp = F(1, 8) if has_child else F(1, 4)
        if not has_child:
            notes.append("Shia rule to confirm: a widow who has no child by "
                         "the deceased traditionally takes no share in land "
                         "itself (only in movables and the value of buildings "
                         "and trees). This script gives her the ordinary "
                         "fraction.")
    for k in spouses:
        res[k] = sp / len(spouses)
    bro = n("full_brother") + n("consanguine_brother")
    sis = n("full_sister") + n("consanguine_sister")
    hajib = Fa and (bro >= 2 or (bro == 1 and sis >= 2) or sis >= 4)
    sib_rels = ("full_brother", "full_sister", "consanguine_brother",
                "consanguine_sister", "uterine_brother", "uterine_sister")
    other = [r for r in by if r not in ("husband", "wife", "father", "mother",
                                        "son", "daughter") + sib_rels]

    if Fa or Mo or has_child:                       # class I
        if any(n(r) for r in sib_rels) or other:
            notes.append("Brothers, sisters and remoter relatives are excluded "
                         "by parents or children (Shia class I excludes class "
                         "II and III).")
        f_key = by["father"][0] if Fa else None
        m_key = by["mother"][0] if Mo else None
        if has_child:
            if Fa:
                res[f_key] = F(1, 6)
            if Mo:
                res[m_key] = F(1, 6)
            fixed = sp + (F(1, 6) if Fa else 0) + (F(1, 6) if Mo else 0)
            if S:
                for k, v in split_2_1(by["son"], by.get("daughter", []),
                                      1 - fixed).items():
                    res[k] = v
            else:
                dsh = F(1, 2) if D == 1 else F(2, 3)
                total = fixed + dsh
                if total > 1:
                    dsh = 1 - fixed
                    notes.append("Shares exceed the estate: Shia law does not "
                                 "reduce everyone (no awl); the shortfall falls "
                                 "on the daughter(s).")
                for k in by["daughter"]:
                    res[k] = dsh / D
                if total < 1:
                    rem = 1 - total
                    pool = {k: res[k] for k in by["daughter"]}
                    if Fa:
                        pool[f_key] = F(1, 6)
                    if Mo and not hajib:
                        pool[m_key] = F(1, 6)
                    elif Mo and hajib:
                        notes.append("Mother takes no part of the surplus "
                                     "because the deceased left brothers or "
                                     "sisters and the father is alive.")
                    base = sum(pool.values(), F(0))
                    for k, v in pool.items():
                        res[k] += rem * v / base
                    notes.append(f"Surplus of {rem} returns (radd) to the "
                                 "daughter(s) and parents in proportion; the "
                                 "spouse does not share in it.")
        else:
            m_sh = F(0)
            if Mo:
                m_sh = F(1, 6) if hajib else F(1, 3)
                if hajib:
                    notes.append("Mother is reduced to 1/6: the father is "
                                 "alive and the deceased left two brothers, "
                                 "or one brother and two sisters, or four "
                                 "sisters (full or consanguine).")
                res[m_key] = m_sh
            rem = 1 - sp - m_sh
            if Fa:
                res[f_key] = rem
            elif Mo:
                res[m_key] += rem
        return res

    if other:
        raise InputError("Shia mode handles spouse, parents, children and "
                         "brothers/sisters. Grandparents, uncles, aunts and "
                         "their descendants (classes II and III) need a "
                         "scholar or advocate.")
    ut = by.get("uterine_brother", []) + by.get("uterine_sister", [])
    full = by.get("full_brother", []) + by.get("full_sister", [])
    ag_b, ag_s = by.get("full_brother", []), by.get("full_sister", [])
    if full:
        if n("consanguine_brother") or n("consanguine_sister"):
            notes.append("Consanguine brothers and sisters are excluded by "
                         "full ones.")
    else:
        ag_b, ag_s = by.get("consanguine_brother", []), by.get("consanguine_sister", [])
    u_sh = F(0)
    if ut:
        u_sh = F(1, 6) if len(ut) == 1 else F(1, 3)
        for k in ut:
            res[k] = u_sh / len(ut)
    rem = 1 - sp - u_sh
    if ag_b:
        for k, v in split_2_1(ag_b, ag_s, rem).items():
            res[k] = v
    elif ag_s:
        for k in ag_s:       # fixed 1/2 or 2/3, surplus returns to them,
            res[k] = rem / len(ag_s)   # shortfall falls on them: net = remainder
        fixed = F(1, 2) if len(ag_s) == 1 else F(2, 3)
        if rem < fixed:
            notes.append("Shares exceed the estate: no awl in Shia law; the "
                         "shortfall falls on the full (or consanguine) "
                         "sister(s).")
        elif rem > fixed:
            notes.append("The surplus returns to the full (or consanguine) "
                         "sister(s), not to uterine siblings or the spouse.")
    elif ut:
        for k in ut:
            res[k] += rem / len(ut)
    elif spouses:
        for k in spouses:
            res[k] = F(1) / len(spouses)
        notes.append("Spouse is the only heir listed. A husband takes the "
                     "whole; for a widow the classical Shia rule gives 1/4 "
                     "and the rest elsewhere, though courts have let her take "
                     "all. Confirm.")
    else:
        raise InputError("No heir that Shia mode can handle is listed.")
    return res


def hindu(people, notes):
    """Dayabhaga order of heirs as applied in Bangladesh, up to brother's sons."""
    by = {}
    for key, rel in people:
        by.setdefault(rel, []).append(key)
    res = {k: F(0) for k, _ in people}
    if by.get("husband"):
        raise InputError("Hindu mode covers a male owner's estate only "
                         "(a woman's stridhan follows different rules, and a "
                         "woman's limited estate returns to the last male "
                         "owner's heirs).")
    caution, LIMITED = HINDU_CAUTION, HINDU_LIMITED

    def equal(keys):
        for k in keys:
            res[k] = F(1, len(keys))

    sons, widows = by.get("son", []), by.get("wife", [])
    daughters_all = sum((by.get(r, []) for r in ("daughter",) + DAUGHTER_KINDS), [])
    if sons or widows:
        units = len(sons) + (1 if widows else 0)
        for k in sons:
            res[k] = F(1, units)
        for k in widows:
            res[k] = F(1, units) / len(widows)
        if widows:
            notes.append("Widow takes a share equal to one son's (Hindu "
                         "Women's Rights to Property Act 1937, s.3) and " + LIMITED)
        if daughters_all:
            notes.append("Daughters take nothing while a son, a predeceased "
                         "son's line or the widow survives.")
        if any(r not in ("son", "wife", "daughter") + DAUGHTER_KINDS for r in by):
            notes.append("Other relatives listed are excluded by the sons "
                         "and widow.")
        notes.append(caution)
        return res
    if daughters_all:
        unmarried = by.get("daughter_unmarried", [])
        fit = by.get("daughter_married", []) + by.get("daughter", [])
        barren = by.get("daughter_sonless", [])
        takers = unmarried or fit
        if takers:
            equal(takers)
            if unmarried and (fit or barren):
                notes.append("Unmarried daughters take first; married "
                             "daughters wait.")
            elif barren:
                notes.append("A daughter who is sonless and past child-"
                             "bearing, or a sonless widow, is excluded under "
                             "the traditional rule.")
            if by.get("daughter") and not unmarried:
                notes.append("Daughters entered without a status are treated "
                             "as married daughters who have or may have sons. "
                             "Use daughter_unmarried / daughter_married / "
                             "daughter_sonless to be exact.")
            notes.append("A daughter " + LIMITED)
            notes.append(caution)
            return res
        notes.append("The only daughters listed are excluded under the "
                     "traditional rule; the estate passes to the next heir.")
    order = [("daughters_son", "daughter's sons (equally, per head)"),
             ("father", "father"), ("mother", "mother"),
             ("full_brother", "full brothers"),
             ("consanguine_brother", "half-brothers by the same father"),
             ("full_brothers_son", "full brother's sons"),
             ("consanguine_brothers_son", "half-brother's sons")]
    for rel, label in order:
        if by.get(rel):
            equal(by[rel])
            notes.append(f"No son, widow or eligible daughter: the estate "
                         f"goes to the {label}.")
            if rel == "mother":
                notes.append("The mother " + LIMITED)
            notes.append(caution)
            return res
    raise InputError("Hindu mode goes as far as brother's sons. Remoter "
                     "heirs (brother's son's son, sister's son, paternal "
                     "grandfather and onward) need an advocate.")


REGISTRY = {}


def build_registry(heirs, notes):
    """A dead person's heirs need to be written only once in the file. Any
    later mention of the same name marked died_after reuses that list."""
    for h in heirs:
        kids = h.get("heirs")
        if kids and h.get("status") == "died_after":
            name = h["name"]
            sig = json.dumps(kids, sort_keys=True, ensure_ascii=False)
            if name in REGISTRY and REGISTRY[name][0] != sig:
                raise InputError(
                    f"'{name}' is listed more than once with different heirs. "
                    "Write that person's heirs once; elsewhere give only the "
                    "name with status died_after.")
            REGISTRY[name] = (sig, kids)
        if kids:
            build_registry(kids, notes)


def check_alive_conflicts(heirs):
    for h in heirs:
        if h.get("status", "alive") == "alive" and h.get("name") in REGISTRY:
            raise InputError(
                f"'{h['name']}' is shown as alive in one place and as dead "
                "(with heirs) in another. Give the same person the same status "
                "everywhere, relative to each death: died_after or died_before.")
        if h.get("heirs"):
            check_alive_conflicts(h["heirs"])


def resolve(node_heirs, law, owner_label, weight, totals, trace, notes, depth=0):
    """Distribute `weight` of the estate among node_heirs of owner_label."""
    people, meta = [], {}
    for i, h in enumerate(node_heirs):
        if "name" not in h or "relation" not in h:
            raise InputError(f"Each heir of {owner_label} needs name and relation.")
        rel = norm_relation(h["relation"])
        status = h.get("status", "alive")
        if status not in ("alive", "died_after", "died_before"):
            raise InputError(f"{h['name']}: status must be alive, died_after "
                             "or died_before.")
        key = f"{depth}:{i}:{h['name']}"
        if status == "died_after" and not h.get("heirs") and h["name"] in REGISTRY:
            h = dict(h, heirs=REGISTRY[h["name"]][1])
        if law == "hindu" and rel in FEMALE and status == "died_after":
            notes.append(f"{h['name']} ({rel}) has since died: her limited "
                         f"estate returns to {owner_label}'s heirs, so the "
                         "shares are worked out as if she were not there. "
                         "Confirm who the heirs were at her death.")
            continue
        if status == "died_before":
            if rel in ("son", "daughter"):
                wanted = ("son", "wife") if law == "hindu" else ("son", "daughter")
                gkids = [g for g in h.get("heirs", [])
                         if norm_relation(g["relation"]) in wanted
                         and g.get("status", "alive") != "died_before"]
                skipped = len(h.get("heirs", [])) - len(gkids)
                if not gkids:
                    notes.append(f"{h['name']} died before {owner_label} "
                                 "leaving no living child: no share.")
                    continue
                if law == "hindu":
                    if rel != "son":
                        notes.append(f"{h['name']} (predeceased daughter): "
                                     "not handled in Hindu mode.")
                        continue
                    skipped = 0
                if skipped:
                    notes.append(
                        f"{h['name']} died before {owner_label}: only "
                        f"{h['name']}'s children take (spouse and others "
                        "listed under them get nothing from this estate).")
                meta[key] = (h, rel, "represented", gkids)
                people.append((key, rel))
            else:
                notes.append(f"{h['name']} ({rel}) died before {owner_label}: "
                             "not an heir.")
            continue
        meta[key] = (h, rel, status, None)
        people.append((key, rel))

    if not people:
        notes.append(f"No heir of {owner_label} is listed; that share "
                     f"({weight}) is unallocated.")
        totals[f"[unallocated: estate of {owner_label}]"] = (
            totals.get(f"[unallocated: estate of {owner_label}]", F(0)) + weight)
        return

    local = []
    if law != "hindu":      # daughter status only matters in Hindu law
        people = [(k, "daughter" if r in DAUGHTER_KINDS else r) for k, r in people]
    shares = {"muslim": faraid, "shia": shia, "christian": christian,
              "hindu": hindu}[law](people, local)
    for msg in local:
        notes.append(f"{owner_label}: {msg}")
    if law == "shia" and SHIA_CAUTION not in notes:
        notes.append(SHIA_CAUTION)

    for key, _ in people:
        h, rel, status, gkids = meta[key]
        frac = shares[key]
        amount = weight * frac
        trace.append((depth, owner_label, h["name"], rel, status, frac, amount))
        if frac == 0:
            totals.setdefault(f"{h['name']} (excluded, no share)", F(0))
            continue
        if status == "alive":
            label = h["name"] + (" [limited estate]" if law == "hindu"
                                 and rel in FEMALE else "")
            totals[label] = totals.get(label, F(0)) + amount
        elif status == "represented":
            males = [g for g in gkids if norm_relation(g["relation"]) == "son"]
            females = [g for g in gkids
                       if norm_relation(g["relation"]) == "daughter"]
            if law in ("muslim", "shia"):
                units = 2 * len(males) + len(females)
                parts = [(g, F(2, units)) for g in males] + \
                        [(g, F(1, units)) for g in females]
                notes.append(
                    f"{h['name']} died before {owner_label}: under MFLO 1961 "
                    f"s.4 {h['name']}'s children take the share {h['name']} "
                    "would have taken.")
            else:
                parts = [(g, F(1, len(gkids))) for g in gkids]
                if law == "hindu":
                    has_w = any(norm_relation(g["relation"]) == "wife" for g in gkids)
                    notes.append(f"{h['name']} died before {owner_label}: his "
                                 + ("sons and his widow take his share equally "
                                    "(the widow as a limited estate, 1937 Act "
                                    "s.3 proviso)." if has_w else
                                    "sons take his share equally."))
            for g, p in parts:
                g_amount = amount * p
                gstat = g.get("status", "alive")
                trace.append((depth + 1, f"{h['name']} (predeceased)",
                              g["name"], norm_relation(g["relation"]),
                              gstat, p, g_amount))
                if gstat == "died_after":
                    if g.get("heirs"):
                        resolve(g["heirs"], law, g["name"], g_amount, totals,
                                trace, notes, depth + 2)
                    else:
                        lab = f"[estate of {g['name']}: heirs not listed]"
                        totals[lab] = totals.get(lab, F(0)) + g_amount
                else:
                    glabel = g["name"] + (" [limited estate]" if law == "hindu"
                             and norm_relation(g["relation"]) in FEMALE else "")
                    totals[glabel] = totals.get(glabel, F(0)) + g_amount
        else:  # died_after
            if h.get("heirs"):
                resolve(h["heirs"], law, h["name"], amount, totals, trace,
                        notes, depth + 1)
            else:
                lab = f"[estate of {h['name']}: heirs not listed]"
                totals[lab] = totals.get(lab, F(0)) + amount
                notes.append(f"{h['name']} has died but no heirs are listed; "
                             "the share is shown as an undivided estate.")


def parse_quick(text):
    heirs = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        rel, _, cnt = part.partition("=")
        rel = norm_relation(rel)
        try:
            cnt = int(cnt) if cnt else 1
        except ValueError:
            raise InputError(f"--quick: the count after '{rel}=' must be a "
                             f"whole number, got '{cnt}'.")
        if cnt < 0:
            raise InputError("--quick: counts cannot be negative.")
        for i in range(cnt):
            heirs.append({"name": f"{rel} {i + 1}" if cnt > 1 else rel,
                          "relation": rel})
    return heirs


def rnd(x, places):
    """Round a Fraction half-up (0.03125 -> 0.0313), as a hand calculator does."""
    q = 10 ** places
    return float(F(int(x * q * 2 + 1) // 2, q)) if x >= 0 else -rnd(-x, places)


def as_number(value, what):
    """Fraction from user input, with a clear message when it is not a number."""
    try:
        txt = str(value).translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789"))
        txt = txt.replace(",", "").strip()
        if "e" in txt.lower():
            raise ValueError
        x = F(txt)
    except (ValueError, ZeroDivisionError):
        raise InputError(f"{what} must be a number, got '{value}'.")
    if x < 0:
        raise InputError(f"{what} cannot be negative.")
    if x > 10 ** 15:
        raise InputError(f"{what} is too large to be a land or money figure.")
    return x


def check_family(data):
    """Shape checks, so a malformed family file gives a message, not a crash."""
    if not isinstance(data, dict):
        raise InputError("The family file must be a JSON object: "
                         '{"heirs": [...]} (see --help).')
    owner_name = str(data.get("propositus", "")).strip()

    def walk(heirs, where, above=()):
        if not isinstance(heirs, list):
            raise InputError(f'"heirs" of {where} must be a list of people.')
        names = [h.get("name") for h in heirs if isinstance(h, dict)]
        for nm in set(names):
            if nm and names.count(nm) > 1:
                raise InputError(
                    f"Two heirs of {where} are both called '{nm}'. Give each "
                    "person a distinct name (add the father's name or a number) "
                    "so their shares are not added together.")
        for h in heirs:
            if not isinstance(h, dict):
                raise InputError(f"Each heir of {where} must be an object with "
                                 '"name" and "relation".')
            if not str(h.get("name", "")).strip() or "relation" not in h:
                raise InputError(f"Each heir of {where} needs name and relation.")
            if not isinstance(h["name"], str) or not isinstance(h["relation"], str):
                raise InputError(f"name and relation of every heir of {where} "
                                 "must be text.")
            if h["name"].strip() in above and h.get("status", "alive") == "alive":
                raise InputError(
                    f"'{h['name']}' is listed as a living heir of {where}, but "
                    f"'{h['name']}' is a person who had already died higher up "
                    "in this family. A dead person cannot inherit: remove the "
                    "entry or use a different name if this is another person.")
            if "heirs" in h and h["heirs"] is not None:
                walk(h["heirs"], h["name"], above + (h["name"].strip(),))
    walk(data.get("heirs"), "the deceased owner",
         (owner_name,) if owner_name else ())
    if not data["heirs"]:
        raise InputError("No heirs are listed.")


def plots_area(plots):
    if not isinstance(plots, list) or not all(isinstance(p, dict) for p in plots):
        raise InputError('"plots" must be a list of {"khatian", "dag", '
                         '"area_decimals"} objects.')
    total = F(0)
    for i, p in enumerate(plots, 1):
        if "area_decimals" not in p:
            raise InputError(f"Plot {i} has no area_decimals.")
        total += as_number(p["area_decimals"], f"area_decimals of plot {i}")
    return total


def compute(data, law=None):
    """Return (law, totals, trace, notes) for a family dict. For other scripts."""
    check_family(data)
    law = law or data.get("law", "muslim")
    if law not in ("muslim", "shia", "christian", "hindu", "custom"):
        raise InputError(f"Unknown law '{law}'. Use muslim, shia, christian, "
                         "hindu or custom.")
    if law == "custom":
        for h in data["heirs"]:
            if "share" not in h:
                raise InputError(f"{h['name']}: custom law needs a \"share\" "
                                 "for every heir, e.g. \"2/13\".")
            as_number(h["share"], f"share of {h['name']}")
    totals, trace, notes = {}, [], []
    owner = data.get("propositus", "the deceased owner")
    if law == "custom":
        for h in data["heirs"]:
            totals[h["name"]] = totals.get(h["name"], F(0)) + F(str(h["share"]))
    else:
        REGISTRY.clear()
        build_registry(data["heirs"], notes)
        check_alive_conflicts(data["heirs"])
        resolve(data["heirs"], law, owner, F(1), totals, trace, notes)
    return law, totals, trace, notes


UNIT_TO_DEC = {"decimal": F(1), "shotangsho": F(1), "acre": F(100),
               "katha": F(165, 100), "bigha": F(33), "sqft": F(10, 4356),
               "sqm": F(107639104, 4356 * 10**7), "ajutangsho": F(1, 100)}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="family JSON file")
    ap.add_argument("--quick", help='e.g. "wife=1,son=2,daughter=3"')
    ap.add_argument("--law", choices=["muslim", "shia", "christian", "hindu", "custom"])
    ap.add_argument("--area", type=str, help="total land area")
    ap.add_argument("--unit", default="decimal", choices=sorted(UNIT_TO_DEC))
    ap.add_argument("--price-per-decimal", type=str)
    ap.add_argument("--total-price", type=str)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--lang", choices=["en", "bn"], default="en",
                    help="language of the calculation notes")
    ap.add_argument("--trace", action="store_true",
                    help="show each step of the distribution")
    a = ap.parse_args()

    try:
        if a.quick:
            data = {"heirs": parse_quick(a.quick)}
        elif a.file:
            try:
                with open(a.file, encoding="utf-8") as fh:
                    data = json.load(fh)
            except OSError as e:
                raise InputError(f"cannot read {a.file}: {e.strerror or e}")
            except ValueError as e:
                raise InputError(f"{a.file} is not valid JSON: {e}")
        else:
            ap.error("give a family JSON file or --quick")
        check_family(data)
        law = a.law or data.get("law", "muslim")
        est = data.get("estate") or {}
        if not isinstance(est, dict):
            raise InputError('"estate" must be an object.')
        area = (as_number(a.area, "--area") * UNIT_TO_DEC[a.unit] if a.area else
                as_number(est["area_decimals"], "estate area_decimals")
                if "area_decimals" in est else None)
        ppd = (as_number(a.price_per_decimal, "--price-per-decimal")
               if a.price_per_decimal else
               as_number(est["price_per_decimal"], "estate price_per_decimal")
               if "price_per_decimal" in est else None)
        total_price = (as_number(a.total_price, "--total-price") if a.total_price
                       else as_number(est["total_price"], "estate total_price")
                       if "total_price" in est else None)
        if est.get("plots"):
            pa = plots_area(est["plots"])
            if area is not None and area != pa and not a.area:
                print(f"WARNING: area_decimals ({float(area):g}) differs from the "
                      f"total of the plots ({float(pa):g}); using area_decimals.")
            area = pa if area is None else area
        law, totals, trace, notes = compute(data, law)
    except InputError as e:
        sys.exit(f"Input problem: {e}")

    grand = sum(totals.values(), F(0))
    rows = []
    for name, fr in totals.items():
        row = {"name": name, "fraction": f"{fr.numerator}/{fr.denominator}",
               "percent": rnd(fr * 100, 4)}
        if area is not None:
            row["area_decimals"] = rnd(fr * area, 4)
        price = (fr * area * ppd if (ppd is not None and area is not None)
                 else fr * total_price if total_price is not None else None)
        if price is not None:
            row["amount_taka"] = rnd(price, 2)
        rows.append(row)

    if a.json:
        print(json.dumps({"law": law, "heirs": rows,
                          "sum": f"{grand.numerator}/{grand.denominator}",
                          "notes": list(dict.fromkeys(notes)),
                          "notes_bn": [note_bn(x) for x in dict.fromkeys(notes)]},
                         ensure_ascii=False, indent=2))
        return

    print(f"Law applied: {law}" + (f"   Estate: {est.get('label')}"
                                   if est.get("label") else ""))
    print("Relations are read relative to the person who DIED (wife = that "
          "person's wife, mother = that person's mother), not to the user.")
    if a.area and a.unit in ("katha", "bigha"):
        print(f"Area entered in {a.unit}: standard value used (1 katha = 1.65, "
              "1 bigha = 33 decimals); local measures differ.")
    if a.trace and trace:
        print("\nSteps")
        for depth, own, name, rel, status, frac, amt in trace:
            tag = {"alive": "", "died_after": " (since died)",
                   "represented": " (died earlier; children take)"}.get(status, "")
            print(f"  {'  ' * depth}{own} -> {name} [{rel}]{tag}: "
                  f"{frac} of that estate = {amt} of the whole")
    heads = ["Heir", "Fraction", "Percent"]
    if area is not None:
        heads.append("Decimals")
    if rows and "amount_taka" in rows[0]:
        heads.append("Taka")
    table = [heads]
    for r in rows:
        line = [r["name"], r["fraction"], f"{r['percent']:.4f}%"]
        if area is not None:
            line.append(f"{r['area_decimals']:.4f}")
        if "amount_taka" in r:
            line.append(f"{r['amount_taka']:,.2f}")
        table.append(line)
    tot = ["TOTAL", f"{grand.numerator}/{grand.denominator}",
           f"{float(grand) * 100:.4f}%"]
    if area is not None:
        tot.append(f"{float(grand * area):.4f}")
    if rows and "amount_taka" in rows[0]:
        whole = (grand * area * ppd if (ppd is not None and area is not None)
                 else grand * total_price)
        tot.append(f"{float(whole):,.2f}")
    table.append(tot)
    widths = [max(len(str(r[i])) for r in table) for i in range(len(heads))]
    print()
    for i, r in enumerate(table):
        print("  ".join(str(c).ljust(w) if j == 0 else str(c).rjust(w)
                        for j, (c, w) in enumerate(zip(r, widths))))
        if i == 0 or i == len(table) - 2:
            print("  ".join("-" * w for w in widths))
    if grand != 1:
        print("\nWARNING: shares do not add up to the whole estate.")
    if notes:
        print("\nটীকা" if a.lang == "bn" else "\nNotes")
        for m in dict.fromkeys(notes):
            print(f"  - {note_bn(m) if a.lang == 'bn' else m}")
    print("\nRounded areas can differ in the last digit; the fractions are exact.")
    print("Arithmetic only, not a legal opinion: confirm the family facts and "
          "the applicable personal law.")


if __name__ == "__main__":
    try:
        main()
    except (OverflowError, RecursionError, ArithmeticError, OSError,
            TypeError, AttributeError, KeyError, ValueError) as e:
        sys.exit(f"Input problem: {type(e).__name__}: {e}. Check the family "
                 "file and numbers against --help.")
