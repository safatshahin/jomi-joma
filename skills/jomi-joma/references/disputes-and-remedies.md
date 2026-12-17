# Disputes and remedies

## Contents
1. Choosing the forum
2. Pre-emption (অগ্রক্রয়)
3. Wrong record
4. Forged or fraudulent deeds
5. Dispossession and land grabbing
6. Title, declaration and possession suits
7. Limitation periods
8. Evidence that carries weight
9. Practical advice

Section text for SAT Act s.96, NAT Act s.24, the Land Crime Act and the Limitation Act was checked on bdlaws and Supreme Court judgments in December 2026. Litigation strategy belongs to an advocate; your job is to help the user understand the options and deadlines.

## 1. Choosing the forum

| Problem | Forum | Law |
|---|---|---|
| Record of rights is wrong | AC Land (miss case), Land Survey Tribunal, or civil court | SAT Act ss.143, 145A; see `mutation-and-record-correction.md` |
| Mutation order is wrong | ADC (Revenue), then Additional Divisional Commissioner, then Land Appeal Board | SAT Act ss.147 to 150 |
| Who owns the land | Civil court: suit for declaration of title, with recovery of possession if out of possession | Specific Relief Act 1877 ss.8, 42 |
| Co-owners cannot divide | Civil court: partition suit | Partition Act 1893; CPC |
| A deed is forged or was obtained by fraud | Civil court: cancellation; and criminal complaint | SRA s.39; Land Crime Act 2023; Penal Code |
| Seller will not complete a registered bayna | Civil court: specific performance, with the balance deposited | SRA ss.12, 21A |
| Thrown out of possession without court order | Executive Magistrate; or civil suit within 6 months | Land Crime Act 2023 s.8; SRA s.9 |
| Risk of violence over possession | Executive Magistrate | CrPC ss.144, 145 |
| A co-sharer sold to an outsider | Civil court: pre-emption case | SAT Act s.96; NAT Act s.24 |
| Tax assessment or arrears | Revenue appeal | LD Tax Act 2023 ss.16, 17 |
| Compensation for acquired land | DC, then Arbitrator | Acquisition Act 2017 |
| Vested property release | Vested Property Return Tribunal | Act of 2001 |
| Official asks for a bribe or refuses service | Hotline 16122; UNO, DC, ADC (Revenue); Anti-Corruption Commission | |

Village arbitration (salish) and mediation settle many family land disputes. An agreed result must still be put into a registered deed to bind anyone.

## 2. Pre-emption (অগ্রক্রয়, শুফা)

The right of a co-sharer to take over a sale made to an outsider by paying the price.

### Agricultural land: SAT Act 1950, s.96 (as replaced in 2006)

- **Who:** a co-sharer tenant of the holding **by inheritance**. A co-sharer by purchase and a mere neighbour no longer qualify. The applicant must also be a person allowed to hold the land under s.90.
- **When:** a portion or share of the holding is **sold** to a person who is not a co-sharer in the holding.
- **Time:** within **two months** of service of the transfer notice under s.89 or, if none was served, within two months of knowledge of the sale; and in no case later than **three years** from registration of the sale deed.
- **Deposit with the application**, or it is dismissed: the consideration stated in the deed; plus **25%** of that as compensation; plus **simple interest at 8% a year** on the consideration from the date of the deed to the date of filing.
- **Parties:** all other co-sharers by inheritance and the purchaser. Other co-sharers may join within the same period or within two months of notice of the application; those who do not lose the right.
- **Result:** the court orders the purchaser to execute and register a sale deed to the pre-emptor within 60 days, failing which the court does it. No tax, duty or fee is payable on that registration. Title passes free of encumbrances created after the sale.
- **Does not apply** to homestead land (s.96(16)), and since the section speaks of a sale it does not reach genuine gifts, heba, exchange, partition, wills or wakf. A transfer dressed up as a gift to defeat pre-emption can be challenged as a disguised sale. A heba-bil-ewaz is a sale in substance and has been treated as open to pre-emption; check current case law.
- **Forum:** the civil court that would hear a suit for possession of that land; appeal to the ordinary civil appellate court.
- Pre-emption rights under Muslim law are expressly saved (s.96(17)).

Work out the deposit with `python3 scripts/land_calc.py preempt --price ... --deed-date ... --filing-date ...` (use `--law nat` for non-agricultural land). Example: sale for ৳10,00,000, application filed six months after the deed: 10,00,000 + 2,50,000 + about 40,000 interest, roughly ৳12,90,000.

### Non-agricultural land: Non-Agricultural Tenancy Act 1949, s.24

- **Who:** a co-sharer tenant of the non-agricultural land (the section is not limited to co-sharers by inheritance).
- **Time:** within **four months** of service of notice of the transfer under s.23, or of knowledge of it.
- **Deposit:** the consideration plus compensation at **5%**.
- Excluded transfers include those to an existing co-sharer whose interest arose otherwise than by purchase, exchange and partition, among others listed in the section.

Whether land is "agricultural" or "non-agricultural" depends on its recorded class and actual use, not only on being inside a municipality; courts look at both.

### Muslim law pre-emption (shufa)

Available to a co-owner (shafi-i-sharik), a participator in appendages such as a shared path or water right (shafi-i-khalit), and an adjoining owner (shafi-i-jar), on a sale. It requires immediate formal demands on hearing of the sale (talab-i-mowasibat, then talab-i-ishhad before witnesses) and a suit within one year (Limitation Act Article 10). It is technical and rarely succeeds without prompt, well-evidenced demands.

### Questions to ask before advising on pre-emption

1. Is the land agricultural or non-agricultural, and is any of it homestead?
2. How is the asker connected to the holding: heir of the recorded owner, or a purchaser?
3. Is the holding still joint? If the seller's share had already been separated into its own khatian by mutation with jomakharij, or by a registered partition, the others are generally no longer co-sharers in that holding and pre-emption fails (general knowledge; confirm).
4. Was it a sale, and to someone who is not already a co-sharer?
5. Date of the deed and its registration; date and manner the asker learned of it (knowledge must be proved: a certified copy application, a witness, a notice).
6. The price stated in the deed (get the certified copy).

Then run `land_calc.py preempt --price ... --deed-date ... --filing-date ... --knowledge-date ...` for the deposit and the last dates. Court fees and advocate's fees are extra and are not in this skill: say so.

### Advice patterns

- For a seller of an undivided share: offer co-sharers first in writing; obtain a signed no-objection or have them join the deed.
- For a co-sharer who hears of a sale: the two-month clock runs from knowledge. Get the certified copy of the deed at once and see an advocate; the full deposit is needed at filing.
- For an outside buyer: check for co-sharers by inheritance and the land's class before buying; homestead and gift transfers are outside s.96.

## 3. Wrong record

See the route table in `mutation-and-record-correction.md`. The key deadlines: 30 days for objections at draft publication, 30 days for the survey appeal, and a short window (verify; commonly one year) for the Land Survey Tribunal after final publication. A wrong khatian does not extinguish title, and a title suit with correction of the record remains possible, but each year of delay strengthens the other side's possession.

## 4. Forged or fraudulent deeds

- **Verify first:** get a certified copy from the sub-registry by deed number and year, and compare with the volume. A deed that is not in the volume, or differs from it, is the starting evidence.
- **Civil:** suit to cancel the instrument (SRA s.39) within three years of knowledge (Limitation Act Article 91), or, where the deed is void and was never acted upon, a declaration that it is void and not binding (six years, Article 120). Join a prayer for possession if dispossessed.
- **Criminal:** the Land Crime Prevention and Remedy Act 2023.
  - s.4 "land fraud": claiming another's land as one's own; transferring land while concealing facts; transferring more than one owns or another's land without authority; impersonation; executing a document with false statements; giving false information to an authority.
  - s.5 "land forgery": making a false document wholly or partly, or dishonestly making someone sign, seal, execute or alter one. Punishable with up to **7 years** and a fine.
  - Offences are cognizable; those under ss.4 and 5 are non-bailable, others bailable and compoundable (s.19). Trial is by a first-class Judicial or Metropolitan Magistrate, to finish within 180 days.
  - The court can order compensation and refer restoration of possession to the Executive Magistrate (s.20).
  - Penal Code offences (cheating, forgery, using a forged document) remain available.
- **Mutation obtained on a forged deed:** miss case to cancel it.

## 5. Dispossession and land grabbing

- **Land Crime Act 2023, s.8:** a person evicted or dispossessed without an order of a competent court or authority may apply to the Executive Magistrate of the area, who can restore the earlier possession. Unlawful occupation is itself an offence under the Act (s.7; check the current penalty).
- **Specific Relief Act s.9:** a suit to recover possession on the basis of prior possession alone, without proving title, if filed within **six months** of dispossession.
- **Title suit with recovery of khas possession:** within 12 years.
- **CrPC s.145:** where a dispute over possession is likely to breach the peace, the Executive Magistrate decides who was in possession and protects it until a civil court decides.
- **CrPC s.144:** temporary restraining order.
- Document the dispossession at once: General Diary at the police station, photographs, witnesses, tax receipts.

## 6. Title, declaration and possession suits

- **Declaration of title** (SRA s.42): the plaintiff proves own title; weakness of the defendant's case is not enough. If the plaintiff is out of possession, a bare declaration fails: add recovery of possession.
- **Permanent injunction** to protect existing possession.
- **Partition:** see `partition-and-co-sharers.md`.
- **Specific performance:** registered contract, plaintiff ready and willing, balance deposited at filing (s.21A).
- Court fees are ad valorem on the suit valuation for recovery of possession and cancellation; fixed for some declarations.
- Jurisdiction follows the value and location of the land (Assistant Judge, Senior Assistant Judge, Joint District Judge).

## 7. Limitation periods (Limitation Act 1908, First Schedule)

| Suit | Period | From |
|---|---|---|
| Possession on prior possession only (SRA s.9) | 6 months | Dispossession |
| Pre-emption under Muslim law (Art. 10) | 1 year | Purchaser taking possession or registration |
| Cancel or set aside an instrument (Art. 91) | 3 years | When the facts became known |
| Specific performance (Art. 113) | 1 year since the 2004 amendment (earlier 3): verify | Date fixed for performance, or notice of refusal |
| Declaration where no other article applies (Art. 120) | 6 years | When the right to sue accrues |
| Recovery of possession after dispossession (Art. 142) | 12 years | Dispossession |
| Possession based on title (Art. 144) | 12 years | When the defendant's possession becomes adverse |
| Pre-emption under SAT s.96 | 2 months; 3-year outer limit | Notice or knowledge; registration |
| Pre-emption under NAT s.24 | 4 months | Notice or knowledge |

Twelve years of open, hostile, uninterrupted possession can extinguish the true owner's title (Limitation Act s.28). Between co-sharers, possession by one is treated as possession for all unless ouster is clearly shown. Minority, fraud and absence can extend time. Always tell the user to have an advocate compute the exact last date.

## 8. Evidence that carries weight

Registered deeds and their certified copies; khatians of every survey (CS has high evidentiary value); mutation orders and DCR; tax receipts over many years; the mouza map and a commissioner's or surveyor's report; possession evidence (cultivation, structures, utility bills, tenants, neighbours); earlier judgments between the same families. E-porcha and online mutation orders are usable as electronic evidence since the Evidence (Amendment) Act 2022.

## 9. Practical advice to give

- Collect and copy every paper before any confrontation.
- Keep paying land tax and keep the receipts.
- Put every demand and offer in writing.
- Do not use force or self-help; it converts a civil strength into a criminal weakness.
- Weigh settlement seriously: land suits commonly run for many years.
- Watch the short deadlines (pre-emption, survey objections, s.9, bayna registration).
