# Using dlrms.land.gov.bd (ভূমি রেকর্ড ও ম্যাপ সেবা)

The Digital Land Record Management System is the government's public portal for survey khatians, mutation khatians and mouza maps. Walked through and confirmed on 17 December 2026; the layout may change, so read the page before acting.

## What it gives without logging in

A free summary of any khatian that has been digitised:

| Field | Label on the page |
|---|---|
| Khatian number | খতিয়ান নং |
| Division, district, upazila | বিভাগ, জেলা, উপজেলা |
| Survey | সার্ভে (সি এস / এস এ / আর এস / বি এস ...) |
| Mouza with J.L. number | মৌজা (for example "১২ - রামপুর") |
| Total area in the khatian | জমির পরিমাণ (in acres: ০.৫৮ একর = 58 decimals) |
| Owner name(s) | মালিকের নাম |
| Dag number(s) | দাগ নং |

That is enough to confirm that a khatian exists, who is recorded on it, its area and its dags, and so to cross-check a deed's tofshil. It does not show each owner's share, the class of each dag, remarks, or the full page: those are on the paid copy.

## Site map

Top menu: হোম, আমাদের সম্পর্কে, জ্ঞাতব্য, পরিপত্র (circulars), আবেদনের অবস্থা (application status), নির্দেশিকা (guide, at `/guideline`), খতিয়ান ও ম্যাপ অনুসন্ধান (search), a cart, and লগইন.

Home page tabs: **সার্ভে খতিয়ান** (survey khatians), **নামজারি খতিয়ান** (mutation khatians), **মৌজা ম্যাপ** (maps), আবেদনের অবস্থা, নির্দেশিকা.

## Searching a survey khatian

The search is a row of cascading lists, left to right. Each choice loads the next column.

1. **বিভাগ**: pick the division.
2. **জেলা**: pick the district.
3. **উপজেলা/থানা**: pick the upazila.
4. **খতিয়ানের ধরন**: the surveys available for that upazila appear (for example সি এস, আর এস, এস এ). If a survey is not listed, it is not online for that upazila.
5. **মৌজা**: a list of "J.L. number - name". Type part of the name in the অনুসন্ধান box to filter. Spellings on the portal can differ from deeds (for example স where a deed writes শ, or ই where a deed writes ঈ); try short fragments and check the J.L. number.
6. **খতিয়ানের তালিকা**: type the khatian number in the "খতিয়ান নং" box and click **খুজুন**. The result appears as "number - owner name".
7. **Double-click the result** to open its summary (the fields above), with two buttons: **ঝুড়িতে রাখুন** (add to cart, to order a copy) and **সংশোধন প্রয়োজন** (report that the record needs correction).

To search by dag number or owner name instead, use **অধিকতর অনুসন্ধান** (advanced search) under the list.

Mutation khatians (নামজারি খতিয়ান tab) and maps (মৌজা ম্যাপ tab) are searched the same way.

## Ordering copies

Shown on the site in December 2026:

- Online copy with QR code (অনলাইন/তাৎক্ষণিক কপি): ৳120, available at once after payment.
- Certified copy (সার্টিফাইড/সত্যায়িত কপি): ৳120, prepared by the DC office and delivered by post (postage extra).
- Mouza map: prepared by DLRS and delivered by post.

Steps for both: search, add to cart, fill in the application form and check out, pay online, then wait for preparation and postal delivery (certified copy and map) or download (online copy). Ordering needs an account (লগইন; the land.gov.bd citizen account) and a payment. Track with **আবেদনের অবস্থা**.

## How to use the portal for a user

**If you have a browser tool that renders pages** (the page is a JavaScript app, so a plain fetch returns nothing useful):

1. Open `https://dlrms.land.gov.bd/` in a new tab and follow the search steps. Take a screenshot after each selection, because the lists are custom widgets and text extraction can lag.
2. Read the summary and report it in a table beside what the user's deed or porcha says, marking matches and mismatches (owner name and spelling, area, dag, J.L. number).
3. Check every survey the deed quotes (SA and RS, or RS and BS), and the mutation khatian if there is one.

**If you have no browser tool**, give the user the steps above and ask for a screenshot of the summary.

Limits to keep:

- Public search and reading summaries need no permission beyond the user's request. **Logging in, entering an OTP or password, adding to cart, checking out and paying are the user's actions**: ask them to do the login themselves, and get an explicit yes with the item and amount before any order or payment.
- Do not try to get round a CAPTCHA, login or rate limit, and do not bulk-harvest records. Look up the plots the user is entitled to ask about: their own, their family's, or land they are considering buying.
- Other people's names appear in these records. Use them for the land question in hand; do not compile profiles of individuals.
- "Not found" means not digitised or a different spelling or survey, not that the khatian does not exist. Fall back to the DC office record room or the AC Land office.
- The summary is a pointer, not proof. For a transaction, get the QR-coded or certified copy and compare the full page.

## Reading the results against a deed

| Portal says | Deed says | Conclusion |
|---|---|---|
| Same khatian, dag, area; owner is the giver | | Record supports the deed |
| Owner is someone else | Giver claims by purchase or inheritance | Mutation has not been done, or the chain needs link deeds: ask for them |
| Area differs | | Check whether the deed covers a share, or the khatian holds more dags |
| Dag not listed in that khatian | | Wrong survey quoted, wrong khatian, or an error in the deed: check the other survey |
| Name spelled differently | | Common; note both spellings for mutation and the deed writer |

## Related portals

`land.gov.bd` (one account for everything), `mutation.land.gov.bd` (e-namjari), `ldtax.gov.bd` (land tax). See `online-services-and-nrb.md`.
