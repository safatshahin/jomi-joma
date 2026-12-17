# Co-sharers (শরিক), partition (বণ্টন) and undivided shares

Statutory points verified on bdlaws in December 2026.

## Undivided ownership

When several people inherit or buy land together, each owns a fraction of every inch until partition (এজমালি, ejmali). A co-sharer may possess any part with the others' consent, but owns no specific piece. Family arrangements of who lives or farms where (আপোষ বণ্টন, verbal partition) are common and often respected, but they are not recorded title.

Work out each person's fraction with `scripts/inheritance.py`, then the area with the land total. State areas to four decimal places of a decimal and keep the fractions.

## Amicable partition deed (বণ্টননামা)

- Heirs are required to partition inherited immovable property amicably, in an instrument signed by all concerned and registered; the revenue officer then revises the khatian on that basis (State Acquisition and Tenancy Act s.143B). A partition instrument among heirs is compulsorily registrable (Registration Act s.17(1)(f)).
- **Everyone must join.** All co-sharers sign, including women and the heirs of dead co-sharers. A minor acts through a guardian. An absent co-sharer signs through a properly made power of attorney. A deed that leaves someone out does not bind that person.
- **Contents:** the deceased and the date of death; every heir and relationship (attach the warish certificate); the whole property in a schedule (mouza, khatian, dag, area); each person's fraction and how it was computed; then a separate schedule for each person giving the specific dags and areas allotted, with boundaries and ideally a sketch map; any equalising payment (owelty) where pieces are unequal in value; access paths and shared features (pond, road); declaration that each takes exclusive possession.
- **Registration fee** by value of the property (Registration Act s.78B): up to ৳3 lakh ৳500; above ৳3 lakh to ৳10 lakh ৳700; above ৳10 lakh to ৳30 lakh ৳1,200; above ৳30 lakh to ৳50 lakh ৳1,800; above ৳50 lakh ৳2,000. Stamp duty and other charges apply in addition: check the current schedule.
- **After registration:** each person applies for mutation with jomakharij to get a separate khatian and holding, then pays tax separately.

Allotments need not match the fractions plot by plot. What must match is the overall value or area each person is entitled to, unless they knowingly agree otherwise. If one takes less land than the share, record why (payment received, better location) so it cannot later be called a mistake.

## When they cannot agree: partition suit (বাটোয়ারা মামলা)

- Filed in the civil court (Assistant Judge, Senior Assistant Judge or Joint District Judge by value) under the Code of Civil Procedure 1908 and the Partition Act 1893.
- All co-sharers must be parties, and the whole joint property should be brought in (partial partition is generally not allowed).
- The court passes a preliminary decree declaring each party's share (ছাহাম, saham), then appoints an advocate commissioner with a surveyor to divide the land by metes and bounds, then a final decree, which is drawn on stamp paper and executed to give possession.
- A co-sharer in possession pays a fixed court fee; one out of possession pays on the value of the share claimed.
- A party who did not ask for a saham in the suit can apply for it before the final decree.
- There is generally no limitation between co-sharers while the property remains joint; time runs only from a clear ouster.
- These suits take years. A negotiated partition deed, even with an unequal split, is usually worth more than a decree.

## Selling an undivided share

- A co-sharer can sell his or her own fraction without the others' consent, but not a specific piece and not more than the fraction.
- The buyer steps into the seller's shoes as a co-sharer and must partition with the rest to get a defined plot.
- A sale deed needs the latest khatian in the seller's name or, for inherited land, in the predecessor's name (Registration Act s.52A), so heirs can sell with the predecessor's khatian plus a warish certificate, but buyers and banks usually insist on mutation first.
- **All sellers must execute.** If several heirs sell together, each signs the bayna and the deed or gives a registered power of attorney. One heir cannot contract for the others' shares; doing so is "transferring another's land without authority", an offence under the Land Crime Prevention and Remedy Act 2023, s.4.
- **Pre-emption risk.** Co-sharers who are not selling may be able to buy out an outside purchaser: see `disputes-and-remedies.md`. Before selling to an outsider, offer the share to the other co-sharers in writing, or get their written no-objection, or have them join the deed as consenting parties.
- Describe the land honestly as an undivided share ("...শতাংশের কাতে অবিভক্ত ... শতাংশ") unless a registered partition has defined the piece.

## Dividing sale proceeds

Money follows the same fractions as the land sold. Use:
```
python3 scripts/inheritance.py family.json            # with price_per_decimal or total_price in "estate"
python3 scripts/land_calc.py share 4.82 --fraction 9/13 --rate 800000
```
When only some co-sharers sell, their fractions of the whole stay as they are; the area sold is the sum of their fractions times the total area, and each seller's money is his or her area times the rate. Record payments per person with receipts; pay by bank transfer or pay order where possible.

## Checklist for a family dividing inherited land

1. Fix the facts: owner, date of death, religion, all heirs, later deaths.
2. List every property with khatian, dag, area, and the documents held.
3. Compute fractions; circulate the table and the assumptions for objections.
4. Get a warish certificate that lists everyone.
5. Agree the physical split with a surveyor's sketch; note access and shared features.
6. Have a deed writer or advocate draft the partition deed; all sign; register.
7. Each applies for separate mutation; pay tax separately.
8. Keep certified copies; give each branch a full set.
