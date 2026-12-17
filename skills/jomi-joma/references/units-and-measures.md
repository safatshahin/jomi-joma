# Units, measures and share notation

Use `scripts/land_calc.py` for every conversion.

## Standard units

| Unit | Bangla | Equals |
|---|---|---|
| Decimal (shotangsho, shotok) | শতাংশ, শতক | 1/100 acre = 435.6 sq ft = 40.47 sq m |
| Acre | একর | 100 decimals = 43,560 sq ft |
| Katha (standard) | কাঠা | 1.65 decimals = 718.74 sq ft in records (20 katha = 1 bigha = 33 decimals); commonly quoted as 720 sq ft. The script uses 1.65 |
| Bigha (standard) | বিঘা | 20 katha = 33 decimals = 14,400 sq ft |
| Chhatak | ছটাক | 1/16 katha = 45 sq ft |
| Ajutangsho | অযুতাংশ | 1/10,000 acre = 0.01 decimal (used on city survey khatians) |
| Hectare | হেক্টর | 2.471 acres = 247.1 decimals |

Records are kept in acres and decimals. On a khatian "০.৫৮" or ".৫৮" means 0.58 acre, that is 58 decimals; deeds sometimes write ".৫৮ শতাংশ" for the same 58 decimals. Decide from context (total of the dag, price) and say which reading you took.

## Local units

Katha, bigha, kani, gonda, kora, kranti, pakhi, nal and others vary by district and sometimes by village.

| Unit | Commonly cited values (confirm locally) |
|---|---|
| Bigha | 33 decimals (standard); elsewhere 30, 35, 40, 48, 52 or more |
| Katha | 1.65 decimals (standard); elsewhere 1.5, 1.75, 2 or more |
| Kani (কানি) | Chittagong, Noakhali, Comilla, Sylhet: "kacha kani" about 40 decimals, "shai kani" about 120 or 160 decimals depending on area |
| Gonda (গন্ডা) as area | 1/20 kani: about 2 decimals with a 40-decimal kani |
| Kora (কড়া) as area | 1/4 gonda |
| Pakhi (পাখি) | Around Dhaka and Mymensingh: roughly 25 to 35 decimals |
| Kear / Kiyar (কেয়ার) | Sylhet: about 30 decimals |

When a user or document uses a local unit, ask what it equals in decimals there, or work back from a stated area, and pass it with `--define name=decimals`. Do not guess.

## Share notation on khatians (ana-gonda)

Older khatians state each co-owner's share of the khatian as parts of sixteen annas, not as a decimal fraction.

| | |
|---|---|
| 16 ana (আনা) | the whole |
| 1 ana | 20 gonda (গন্ডা) |
| 1 gonda | 4 kora (কড়া) |
| 1 kora | 3 kranti (ক্রান্তি) |
| 1 kranti | 20 til (তিল) |

So 1 ana = 1/16, 1 gonda = 1/320, 1 kora = 1/1280, 1 kranti = 1/3840, 1 til = 1/76,800.

```
python3 scripts/land_calc.py ana --ana 5 --gonda 6 --kora 2 --area 120
```

Old khatians write annas with special marks rather than digits (as commonly described: "৴" one anna, "৵" two, "৶" three, "৷" four annas or a quarter, "৷৷" eight annas or half, "৸" twelve annas). They are hard to read from photos and conventions vary, so confirm any reading against the area column, the other co-owners' shares adding to sixteen annas, or a typed copy. Newer khatians print the share as a decimal such as ০.৩৩৩ or ১.০০০.

The same word gonda or kora can mean a fraction of ownership on a khatian and an area on the ground in the south-east. Work out which from the column it is in.

## Linear measures

1 link = 7.92 inches; 100 links = 1 chain = 66 feet; 1 hat (cubit) = 18 inches; 1 nal varies. Mouza maps are usually at 16 inches to a mile (1:3960), dense areas at 32 or 64 inches.

## Rounding

Compute with fractions and round only for display: four decimal places for decimals of land, whole taka for money. Rounded shares of several heirs may add to slightly more or less than the total; say so and keep the fractions as the authority.
