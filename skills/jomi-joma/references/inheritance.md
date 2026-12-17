# Inheritance (উত্তরাধিকার) and heirs' shares

## Contents
1. First questions
2. Muslim law (Sunni Hanafi) as applied in Bangladesh
3. Children who died before the owner (MFLO s.4)
4. Heirs who died after the owner (successive deaths)
5. Using the calculator
6. Shia (Ithna Ashari) families
7. Hindu and Buddhist families
8. Christian families
9. Warish certificate and succession certificate
10. Gifts, wills and other things that change the picture
11. Common mistakes

## 1. First questions

Inheritance follows the personal law of the deceased, so before any arithmetic establish:

1. The religion (and for Muslims, Sunni or Shia) of the person who owned the land.
2. The date or at least the order of every relevant death. Whether a child died before or after the parent changes who inherits.
3. Everyone alive at the moment the owner died: spouse(s), parents, children, and, if there is no son, brothers, sisters and more distant male-line relatives.
4. What the owner actually owned at death (their own share, after any gift, sale or partition made in life).
5. Debts, funeral costs and any valid will come out first.

Shares are fixed at the moment of death. A later death does not re-open the earlier estate; it starts a new one.

## 2. Muslim law (Sunni Hanafi)

Source: Muslim Personal Law (Shariat) Application Act 1937 applies Muslim law to inheritance; the rules are the classical Hanafi rules, modified by the Muslim Family Laws Ordinance 1961, s.4. Most Bangladeshi Muslims are Sunni Hanafi. Shia (Ithna Ashari) rules differ substantially: for a Shia estate use section 6 and `--law shia`, not these tables. Ask which school the family follows whenever the answer could differ (daughters only, grandparents, siblings).

### Sharers (fixed fractions)

| Heir | Share | Condition |
|---|---|---|
| Husband | 1/4 | The wife left a child (or a predeceased child's children) |
| | 1/2 | No child |
| Wife (all wives together) | 1/8 | The husband left a child |
| | 1/4 | No child |
| Father | 1/6 | There is a child; if there is no son he also takes any residue |
| | residue | No child |
| Mother | 1/6 | There is a child, or two or more brothers/sisters of any kind |
| | 1/3 | Otherwise |
| | 1/3 of what is left after the spouse | Spouse and both parents, no child, fewer than two siblings |
| Daughter (no son) | 1/2 | One daughter |
| | 2/3 shared | Two or more |
| Daughter with a son | residuary | Each son takes twice each daughter |
| Paternal grandfather | as the father | Only when the father is dead |
| Grandmother | 1/6 shared | Only when the mother is dead; the father's mother is also excluded by the father |
| Uterine brother/sister (same mother) | 1/6 one; 1/3 shared equally by two or more | Only if no child, father or paternal grandfather |
| Full sister (no full brother) | 1/2 one; 2/3 two or more | Only if no child, father or grandfather |
| | residuary with daughters | If there are daughters but no son |
| Consanguine sister (same father) | 1/2 or 2/3 like a full sister | No full brother or full sister |
| | 1/6 | With exactly one full sister |

### Residuaries (take what is left, in this order)

1. Sons (with daughters, 2:1).
2. Father, then paternal grandfather.
3. Full brothers (with full sisters, 2:1); full sisters alone when there are daughters.
4. Consanguine brothers (with consanguine sisters, 2:1).
5. Full brother's sons, then consanguine brother's sons.
6. Full paternal uncles, consanguine paternal uncles, then their sons.

A nearer class excludes a further one. A son excludes all brothers, sisters, nephews and uncles. In the Hanafi view applied in Bangladesh, the father and the paternal grandfather exclude brothers and sisters.

### Adjustments

- **Awl (আউল):** if the fixed shares add up to more than the whole, every share is reduced in proportion. Example: husband 1/2, two full sisters 2/3, mother 1/6 add to 8/6, so they take 3/8, 4/8, 1/8.
- **Radd (রদ):** if shares add up to less than the whole and there is no residuary, the surplus goes back to the sharers in proportion, but not to the husband or wife while any other heir exists. Example: mother and two daughters take 1/5, 2/5, 2/5.
- A spouse who is the only heir takes the whole in Bangladeshi practice.

### Who never inherits (in Hanafi intestacy)

Stepchildren and step-parents; adopted children (adoption gives no inheritance right in Muslim law); a divorced spouse after the divorce is complete; a person who caused the death; daughters' children while nearer heirs exist, except through s.4 below. A non-Muslim does not inherit from a Muslim under the classical rule.

### Worked examples

Run these with `scripts/inheritance.py --quick "..."`:

| Heirs | Result |
|---|---|
| wife, 2 sons, 3 daughters | wife 1/8; each son 1/4; each daughter 1/8 |
| husband, daughter, father, mother | 3/13, 6/13, 2/13, 2/13 (awl) |
| wife, 2 daughters, full paternal uncle | wife 1/8; daughters 1/3 each; uncle 5/24 |
| wife, daughter, full sister | 1/8, 1/2, 3/8 (sister is residuary with the daughter) |
| father, daughter | 1/2 each (father 1/6 plus residue) |
| 5 sons, 3 daughters | each son 2/13, each daughter 1/13 |

The daughter-only family is where families most often go wrong: daughters do not take everything while a brother, nephew or uncle of the deceased is alive. One daughter takes 1/2, two or more share 2/3, and the residue goes to the nearest male-line relative (or returns to the daughters if there is none).

## 3. Children who died before the owner (MFLO 1961, s.4)

Text: if a son or daughter of the propositus dies before the succession opens, that child's children living when the succession opens receive, per stirpes, the share the son or daughter would have received if alive.

How it is applied:
- Treat the dead child as alive to work out everyone's shares.
- Give that child's share to his or her children only, sons taking twice daughters.
- The dead child's widow or husband gets nothing from the grandparent's estate.
- It covers children of a predeceased son or daughter; it has not been extended to great-grandchildren as a class, and it does not help children of a predeceased brother.
- If the dead child left no living child, ignore him or her.

In the calculator this is `"status": "died_before"` with the grandchildren listed under `"heirs"`.

## 4. Heirs who died after the owner

Someone who was alive when the owner died took a share at that moment, even if no paper was ever made. When that person dies, the share passes to that person's own heirs by a fresh calculation: spouse, children, and parents if alive. This is how a widow of a dead son, or a daughter's husband, comes to hold part of the grandparent's land.

In the calculator this is `"status": "died_after"` with that person's heirs listed under `"heirs"`. List the heirs of each dead person relative to that person (a dead son's "wife", "son", "mother"), including any who appear elsewhere in the family; the script adds up a person's shares from every route by name, so spell names identically.

**Relations are always relative to the person who died, never to the user.** A user who says "my mother" about their father's estate means the deceased's *wife*; "my uncle" is the deceased's *brother*; "my sister" is the deceased's *daughter*. Translate before running the script: entering "mother" would make her the deceased's mother and give a wrong answer without any error.

**A person who inherits twice and has since died** is the commonest pattern: a grandmother inherits from her husband, then from a son who dies before her, then dies herself. Write her own heirs once, where she first appears; everywhere else list her by the same name with `"status": "died_after"` and no heirs, and the script reuses the list:

```json
{"law": "muslim", "propositus": "Grandfather", "heirs": [
  {"name": "Grandmother", "relation": "wife", "status": "died_after", "heirs": [
     {"name": "Rahim", "relation": "son"},
     {"name": "Hasina", "relation": "daughter"},
     {"name": "Karim", "relation": "son", "status": "died_before",
      "heirs": [{"name": "Rafi", "relation": "son"}]}]},
  {"name": "Karim", "relation": "son", "status": "died_after", "heirs": [
     {"name": "Salma", "relation": "wife"},
     {"name": "Grandmother", "relation": "mother", "status": "died_after"},
     {"name": "Rafi", "relation": "son"}]},
  {"name": "Rahim", "relation": "son"},
  {"name": "Hasina", "relation": "daughter"}]}
```

Here Karim died after his father but before his mother, so he is `died_after` under the grandfather and `died_before` under the grandmother. The script stops with a message if one name is given two different heir lists, or is alive in one place and dead in another.

When names are not given, use clear labels ("Dada", "Dadi", "Son 2") and say so; ask for real names before making a sheet anyone will sign. State as assumptions, without stopping to ask, the things users rarely mention: that the deceased's own parents had died earlier, that there was one spouse, and that the land was wholly the deceased's.

Remember that the dead person's surviving parent is an heir too: if a son dies after his father but while his mother is alive, the mother takes 1/6 of the son's estate.

## 5. Using the calculator

Flat list:
```
python3 scripts/inheritance.py --quick "wife=1,son=2,daughter=3" --area 33 --unit decimal
python3 scripts/inheritance.py --quick "husband,daughter,father,mother" --total-price 5000000
```

Family file (see `assets/family-example.json`):
```json
{
  "law": "muslim",
  "estate": {"label": "RS dag 215", "area_decimals": 33, "price_per_decimal": 100000},
  "propositus": "Name of the owner who died",
  "heirs": [
    {"name": "Karim", "relation": "son"},
    {"name": "Rahim", "relation": "son", "status": "died_after",
     "heirs": [{"name": "Rahim's widow", "relation": "wife"},
               {"name": "Rahim's son", "relation": "son"}]},
    {"name": "Salma", "relation": "daughter", "status": "died_before",
     "heirs": [{"name": "Salma's son", "relation": "son"}]}
  ]
}
```
Run with `--trace` to show each step, `--json` for machine output.

Relations accepted: husband, wife, father, mother, son, daughter, paternal_grandfather, maternal_grandmother, paternal_grandmother, full_brother, full_sister, consanguine_brother, consanguine_sister, uterine_brother, uterine_sister, full_brothers_son, consanguine_brothers_son, full_paternal_uncle, consanguine_paternal_uncle, full_paternal_uncles_son, consanguine_paternal_uncles_son. "brother", "sister", "widow", "uncle", "nephew" are accepted as shorthand for the full-blood versions.

Other laws: `--law shia`, `--law hindu` and `--law christian` (or `"law"` in the family file); see the sections below for what each covers. Hindu mode also accepts daughter_unmarried, daughter_married, daughter_sonless and daughters_son.

Limits of the Sunni mode: no distant kindred (daughter's children outside s.4, maternal relatives), no missing persons, no unborn child, no bequests. When the script prints a note, pass it on to the user. When a case is outside these limits, say so and explain the rule instead of forcing a number.

For a printable sheet grouped by branch, with plots, subtotals and signature lines, run `scripts/farayez_sheet.py` on the same file (see `drafting-documents.md`).

Present the result as a table: heir, relationship, fraction, percentage, area, and money if a price is known. Then state the assumptions (order of deaths, no surviving spouse or parent, everyone Sunni Muslim) so the family can correct any that are wrong.

## 6. Shia (Ithna Ashari) families

A small minority in Bangladesh, but the result can differ sharply from Sunni law, so confirm the school. Checked against published summaries of Ithna Ashari law; `--law shia` implements what follows. Treat results as an outline for a Shia scholar or advocate to confirm.

**Classes instead of residuaries.** Heirs fall into three classes, and any heir in a nearer class excludes every heir in a further one:

1. Class I: parents; children and their descendants.
2. Class II: grandparents; brothers and sisters and their descendants.
3. Class III: paternal and maternal uncles and aunts and their descendants.

The husband or wife inherits alongside whichever class takes. There is no priority for male-line relatives: a single daughter excludes the deceased's brother and takes everything after the spouse.

**Shares in class I**

| Heir | Share |
|---|---|
| Husband | 1/4 with a child, otherwise 1/2 |
| Wife | 1/8 with a child, otherwise 1/4 |
| Father | 1/6 with a child; otherwise the residue |
| Mother | 1/6 with a child; otherwise 1/3 of the whole, reduced to 1/6 only if the father is alive and the deceased left two brothers, or one brother and two sisters, or four sisters (full or consanguine) |
| Daughter(s) without a son | 1/2 for one, 2/3 for two or more |
| Sons and daughters together | the residue, 2:1 |

**No awl.** If fixed shares exceed the estate, the shortfall is taken from the daughter(s) (or, in class II, the full or consanguine sisters); the spouse and parents keep their full shares. Example: husband, both parents, two daughters: husband 1/4, parents 1/6 each, daughters share the remaining 5/12.

**Radd.** A surplus returns to the daughter(s) and parents in proportion to their shares. The spouse does not share in it, and the mother does not if she is reduced by the deceased's siblings as above. Example: daughter and both parents take 3/5, 1/5, 1/5.

**Class II, siblings only** (what the script handles): uterine siblings 1/6 for one or 1/3 shared equally; full siblings exclude consanguine ones; brothers and sisters of the full (or consanguine) blood take the rest 2:1; sisters alone take their share plus any surplus, or bear any shortfall. Grandparents inherit together with siblings under detailed rules the script does not cover, nor does it cover class III: it stops with a message.

**Points to raise**

- Which school applies is a question of fact about the deceased. Union parishads and land offices assume Sunni shares by default, so a Shia family should expect to show it (family practice, marriage and burial records, a statement from their mosque or anjuman) on the warish certificate application and in mutation.
- A widow who has no child by the deceased traditionally takes no share in land itself, only in movables and the value of buildings and trees. The script prints a reminder and does not apply this.
- MFLO 1961 s.4 applies to all Muslims in Bangladesh, so a predeceased child's children take that child's share; the script applies it.
- A wife as sole heir: classical doctrine gives her 1/4 only; courts in the subcontinent have let her take all. Flag it.
- The eldest son's special entitlement to certain personal effects (habwa) does not concern land.

## 7. Hindu and Buddhist families

Bangladesh applies the Dayabhaga school of Hindu law, largely unreformed; the Indian Hindu Succession Act 1956 does not apply. Buddhists are generally governed by the same rules. `--law hindu` implements the order below for a **male** owner's estate, as far as brother's sons, and marks each female heir's row "[limited estate]". It is an outline: an advocate must confirm any actual division.

**Order of heirs** (each group excludes the next):

1. Sons. A predeceased son's sons take his share between them.
2. With them, under the Hindu Women's Rights to Property Act 1937, s.3: the owner's **widow** takes a share equal to one son's; the **widow of a predeceased son** takes like a son if that son left no son, and like a son's son (an equal share within her husband's branch) if he did.
3. Daughters, if there is no son, son's line or widow: unmarried daughters first; then married daughters who have or may have sons; a daughter who is sonless and past child-bearing, or a sonless widow, is traditionally excluded.
4. Daughter's sons, equally per head.
5. Father. 6. Mother. 7. Full brothers. 8. Half-brothers by the same father. 9. Full brother's sons. 10. Half-brother's sons.
11. Then brother's son's sons, sister's sons, paternal grandfather and onward: beyond the script.

**Limited estate.** A widow, daughter or mother inherits for life only: she may enjoy the property and can sell only for legal necessity, and on her death it goes to the last male owner's heirs (the "reversioners"), not to her own heirs. In September 2020 the High Court Division held that the widow's right under the 1937 Act covers agricultural as well as non-agricultural land. When a female heir in the family file is marked as having died later, the script leaves her out and shares the estate among the others, with a note; check who the heirs actually were at her death.

**Selling a limited estate.** "Legal necessity" means such things as paying the husband's debts, government dues on the land, maintenance of herself and dependants, a daughter's marriage, medical or funeral and religious expenses. A sale without necessity passes only her life interest: the buyer holds while she lives and the reversioners can recover the land after her death. In practice a buyer will insist that the sons and other reversioners join the deed or consent in writing. This paragraph is general knowledge of Dayabhaga law: an advocate must confirm it for the case, and the 2020 High Court ruling should be checked for any later appeal.

**Example** (`--law hindu`): owner leaves one son, his widow, the widow of a predeceased son A (no children), and the widow and one son of predeceased son B. Four units: son 1/4, widow 1/4, A's widow 1/4, B's widow 1/8, B's son 1/8. A living daughter takes nothing.

**Other points**

- Stridhan (a woman's own absolute property) passes to her own heirs under separate rules, not covered here.
- A Hindu may make a will of the whole property, the usual way families provide for daughters.
- Conversion and other disqualifications are affected by the Caste Disabilities Removal Act 1850.
- Mitakshara joint-family rules, which apply to few families in Bangladesh, differ.
- Ask whether land in a Hindu family's history was ever listed as vested property; see `special-land-categories.md`.

## 8. Christian families

Succession Act 1925, intestate rules (the calculator's `--law christian` covers the common cases):

- Spouse and lineal descendants: spouse 1/3, descendants 2/3.
- Children share equally, sons and daughters alike; children of a dead child take that child's share.
- Spouse and no descendants, but relatives: spouse 1/2, relatives 1/2; among relatives the father comes first, then mother, brothers and sisters equally.
- No spouse: descendants take all.
- A widower has the same rights in his wife's estate as a widow in her husband's.

Christians may will their whole property; probate may be required.

## 9. Warish certificate and succession certificate

- **Warish (heirship) certificate:** issued by the union parishad chairman, municipal mayor or city corporation councillor for the deceased's permanent address. It lists the heirs and relationships. Needed for mutation by inheritance, partition deeds and sales by heirs. It is evidence, not a court finding; a wrong one can be challenged. Check it lists every heir, including daughters, the widow, and children of dead children.
- **Succession certificate:** issued by the District Judge's court under the Succession Act 1925, needed mainly for debts and securities (bank money, shares), not for land.
- An online inheritance calculator is run by the government (uttoradhikar.gov.bd); check it is current before recommending it.

## 10. Things that change the picture

- **Debts first:** funeral costs and debts are paid before heirs take, and a wife's unpaid dower (মোহরানা) is a debt of her husband's estate.
- **Gift in life:** land validly given by registered heba with possession during the owner's life is not part of the estate. Check dates and whether possession passed.
- **Will:** a Muslim can will only one third, and not to an heir without the other heirs' consent.
- **Sale by one heir before partition:** valid only to the extent of that heir's undivided share.
- **Daughters' and sisters' shares "given up":** a verbal waiver is not a transfer. A share passes only by a registered deed (heba, sale or partition deed).
- **Possession by one branch for decades** does not by itself extinguish co-heirs' title; limitation among co-sharers needs clear ouster.
- **Minors:** a minor's share needs the guardian (and for sale, usually court permission under the Guardians and Wards Act 1890).

## 11. Common mistakes

- Dividing among living children only and forgetting the widow, a parent, or a dead child's family.
- Treating a child who died before the parent the same as one who died after. Before: only that child's children take (s.4). After: that child's spouse, children and surviving parent take.
- Giving daughters the whole estate where there is no son.
- Applying Muslim fractions to a Hindu or Christian family, or Sunni rules to a Shia family.
- Using rounded percentages for money; keep exact fractions and round only the final figures.
- Assuming shares equal the pieces each branch happens to occupy.
