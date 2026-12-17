# Buying and selling land or a flat

## Due diligence before paying anything

Work through these with the buyer. Each item names the paper and what to look for; `reading-documents.md` explains how to read them.

1. **Seller's identity and capacity.** NID matches the name on the khatian and deeds. If the seller acts for others: registered power of attorney, still valid, principal alive. If a guardian sells a minor's share: court permission. If heirs sell: warish certificate listing all heirs, and every heir signs.
2. **Title chain for at least 25 years.** CS or SA khatian, then every deed and inheritance step to the seller, each followed by mutation. No gaps, no area growth along the chain.
3. **Current record.** Latest khatian (RS/BS or mutation khatian) in the seller's name for this dag and area. Get it yourself from `dlrms.land.gov.bd` or the AC Land office, not only from the seller.
4. **Tax.** Dakhila up to the current year in the seller's name.
5. **Deed verification.** Search the sub-registry for the seller's own deed (certified copy by deed number and year) and for any later transfers or mortgages of the same land (search of the index for the relevant years, often called a non-encumbrance search).
6. **On the ground.** Visit with a surveyor (আমিন) and the mouza map. Confirm the dag, measure the area, check who is in possession, access to a public road, and neighbours' account of ownership and disputes.
7. **Status of the land.** Not khas, vested (ক তফসিল), abandoned, wakf, debottar, forest or acquired; not earmarked for acquisition (ask at the DC office land acquisition section); not in a river, canal or road alignment.
8. **Litigation and bank.** Ask the seller in writing; check the local civil court and, for flats and urban land, bank mortgage (the original deed held by a bank is a sign).
9. **Co-sharers.** If the seller holds an undivided share or the land was inherited, identify the co-sharers and deal with pre-emption (written no-objection or joining the deed).
10. **Agricultural land ceiling.** Agricultural holdings are capped at 60 bighas (Land Reform Act 2023); see `special-land-categories.md`.
11. **For flats:** developer's registration (Real Estate Development and Management Act 2010), approved plan from RAJUK or the relevant authority, land owner's deed and power of attorney to the developer, the allotment agreement, share of land transferred with the flat, utility and service charge arrears, occupancy.

No single paper is enough. The warning sign is a seller who discourages independent checking or presses for speed.

## The contract for sale (bayna)

See `deeds-and-transfers.md` for the law. The essentials: written, signed by all sellers and the buyer, **registered within 60 days**, modest fixed fee. An unregistered bayna cannot be enforced by specific performance.

### Checking a draft bayna

| Point | What to look for |
|---|---|
| Parties | Every owner of the land being sold is named and signs, or a valid power of attorney is cited. One co-sharer cannot bind the others |
| Title words | How the sellers own it (inheritance from whom, purchase by which deed) |
| Tofshil | District, upazila, mouza, J.L., every khatian and dag with survey type, class, area sold out of the total, boundaries or "undivided share" stated |
| Price | Rate and total agree (`land_calc.py price`); amount in figures and words agree |
| Advance | Amount, date and mode of payment; receipt acknowledged; how it is split among sellers |
| Balance and deadline | Amount; a calendar date (`land_calc.py deadline`), not only "within N days" |
| Seller's duties | Mutation in sellers' names, tax paid up, documents handed over, clear title, all co-sharers' consent |
| Default | What happens if the buyer fails (forfeiture) and if the seller fails (refund, compensation, specific performance). One-sided clauses invite dispute |
| Costs | Who pays registration costs and the seller's tax at source |
| Possession | When it passes |
| Signatures | All parties, two witnesses, deed writer; photos and NIDs as the registry requires |
| Registration | Presented within 60 days of signing |

Run every figure through the scripts and report mismatches precisely. Point out legal weaknesses (unregistered, missing sellers, undivided share with outside co-sharers) before style issues.

## The sale deed and after

1. Seller completes mutation and tax; both sides assemble documents (s.52A list in `deeds-and-transfers.md`).
2. A licensed deed writer drafts in the prescribed format; value is at least the government's minimum (mouza) rate for that class.
3. Pay stamp duty, registration fee, local government tax and tax at source by pay order or online as required (`registration-and-costs.md`).
4. Execute before the sub-registrar with identification, photos and thumb impressions.
5. Collect the receipt; later collect the original deed with it. Get a certified copy meanwhile.
6. Buyer applies for mutation, then pays land tax in his or her own name.
7. Take possession with a measured handover; fence or mark boundaries.

## Selling: what the seller should prepare

Mutation khatian and DCR in own name; dakhila to date; original deed and bhaya deeds; NID, TIN where required; warish certificate and all heirs if inherited; power of attorney if selling for someone abroad; written no-objection from co-sharers when selling an undivided share to an outsider.

## Price and "deed value"

Registries assess duty on the higher of the declared price and the notified minimum rate for the mouza and class. Declaring less than the real price is unlawful, weakens the buyer's position if the sale is later set aside (only the deed value is recoverable), and affects pre-emption deposits. Do not advise or help with under-declaration.
