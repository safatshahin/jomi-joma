# Registration: procedure, time limits and costs

Rates below are indicative and change with each budget and gazette. Before quoting a cost as current, check the Directorate of Registration (`rd.portal.gov.bd`) fee and tax list, or use its cost calculator, and say when you checked.

## Where and when

- Register at the sub-registry office in whose area the land lies.
- A deed should be presented within **three months** of execution; delay can be condoned on a fine for a further period (Registration Act ss.23 to 25; general knowledge, confirm the periods).
- A document executed outside Bangladesh may be presented within **six months** of arriving in Bangladesh (s.26, extended from four months by the Registration (Amendment) Act 2026).
- A contract for sale must be presented within **60 days** (s.17A, from 1 January 2026).
- Electronic presentation and registration were enabled in 2026 (new Part XIIA, s.77A), with rules to follow. Check how far it has been implemented at the office concerned.
- Refusals and delays: an appeal to the Registrar against a refusal is to be decided in 45 days, and an application where execution is denied in 30 days (ss.72, 73 as amended in 2026).

## Fixed fees set in the Act (verified on bdlaws, December 2026)

| Document | Registration fee |
|---|---|
| Contract for sale, value up to ৳5 lakh | ৳500 |
| Contract for sale, above ৳5 lakh to ৳50 lakh | ৳1,000 |
| Contract for sale, above ৳50 lakh | ৳2,000 |
| Heba or gift between spouses, parents and children, grandparents and grandchildren, full brothers and sisters | ৳100 |
| Partition instrument, up to ৳3 lakh | ৳500 |
| Partition, above ৳3 lakh to ৳10 lakh | ৳700 |
| Partition, above ৳10 lakh to ৳30 lakh | ৳1,200 |
| Partition, above ৳30 lakh to ৳50 lakh | ৳1,800 |
| Partition, above ৳50 lakh | ৳2,000 |
| Mortgage up to ৳5 lakh | 1% of the amount (minimum ৳200, maximum ৳500) |
| Mortgage above ৳5 lakh to ৳20 lakh | 0.25% (minimum ৳1,500, maximum ৳2,000) |
| Mortgage above ৳20 lakh | 0.10% (minimum ৳3,000, maximum ৳5,000) |

(Registration Act ss.78A, 78B.) Stamp duty and small fixed fees (e-fee, N-fee for copying pages, affidavit stamp, court fee on notices) are extra. Press reports in 2025 put the total government cost of a qualifying heba at about ৳100 registration fee plus about ৳1,000 stamp duty plus small fees: verify.

## Sale deed (saf kabala): components

| Component | Indicative rate | Notes |
|---|---|---|
| Stamp duty | 1.5% of deed value | Stamp Act 1899, Schedule I |
| Registration fee | 1% | |
| Local government tax | 2% to 3% | Depends on city corporation, municipality, cantonment or union |
| Tax at source (seller's income tax) | Varies widely | Set per mouza or area and class under the Income Tax Act 2023 and rules, as a percentage of deed value or a minimum per katha or decimal, whichever is higher. Rates were cut in the 2025-26 budget (for example 8% to 6%, 6% to 4%, 4% to 3% by area type) |
| VAT | Applies to developer sales of flats and plots | |
| Fixed fees | E-fee, N-fee (about ৳240 reported), affidavit stamp, court fee | |

The tax at source is legally the seller's, though sale agreements often make the buyer pay it. In rural unions the total commonly comes to roughly 6% to 8% of deed value; in major city areas it is higher. Always compute for the specific sub-registry, mouza and class.

After looking up the rates, itemise with `python3 scripts/land_calc.py regcost --value ... --stamp ... --regfee ... --local ... --source ... --fixed ...`.

How to estimate for a user: get the sub-registry, mouza, class of land, area and deed value; look up the current rates; show each component as a line with its rate and amount and a total; state the date and source of the rates.

## Minimum value

Each mouza has a notified minimum price per decimal by class of land, revised periodically. Duty is charged on the declared price or this minimum, whichever is higher. The list is at the sub-registry.

## What the registry needs for a sale

The deed in prescribed format; the s.52A particulars and attachments (latest khatian, ownership history, sketch map, affidavit); parties' NIDs and passport photos; TIN where the value or location requires it; tax and fee payment proofs; up-to-date land tax receipt; witnesses and an identifier.

## After registration

The office gives a receipt naming the date to collect the original deed (it can take weeks or longer while the volume is written up). A certified copy can be had sooner. The sub-registrar sends an LT notice to AC Land; the buyer should still apply for mutation.

## Copies and searches

- Certified copy of a registered deed: apply at the same sub-registry (older volumes at the district record room) with deed number, year and parties; fee by page.
- Index search to find deeds by name or property for given years: fee per year searched.
- Use these to verify any important deed before relying on a photocopy.

## Cost of registering a bayna

The registration fee is fixed by s.78A: Tk 500 where the price is up to 5 lakh, Tk 1,000 up to 50 lakh, Tk 2,000 above that (checked December 2026). The stamp for a bayna and the small office fees (e-fee, N-fee, affidavit stamp, deed writer's charge) are not recorded in this skill: say so, give the fixed fee, and tell the user to confirm the rest at the sub-registry or with the deed writer. `land_calc.py regcost` is for transfer deeds with percentage rates and does not fit a bayna.
