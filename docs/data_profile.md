# Zippto v1.1 | Input profile
Public version omits individual records. Full samples stay in data/processed/profile.md.

## cost_rider_by_hour.csv

```text
hour,rider_cost_per_order
0,58.0
1,58.0
2,58.0
3,58.0
4,42.0
5,42.0
6,34.0
7,34.0
8,34.0
9,34.0
10,34.0
11,34.0
12,34.0
13,34.0
14,34.0
15,34.0
16,34.0
17,34.0
18,34.0
19,34.0
20,34.0
21,34.0
22,42.0
23,42.0

```

## cost_sheet.json

```text
{
 "gross_margin_on_goods": 0.22,
 "packaging_cost_per_order": 7.0,
 "night_store_cost_per_store_per_night_inr": 2300.0,
 "notes": "Net revenue = 22% of (GMV - discount) + delivery fee. Night store cost applies to night-enabled stores for every night (00:00-04:00 IST) since launch, spread over that store-night's orders."
}
```

## customers.csv

```text
42,000 rows
               type  null  distinct
customer_id  object     0     42000
city         object     0         4
signup_date  object     0       400
city
Bengaluru    14374
Mumbai       12641
Gurugram      7527
Hyderabad     7458
```

## experiment_assignment.csv

```text
42,000 rows
                    type  null  distinct
customer_id       object     0     42000
experiment_group  object     0         2
assigned_at       object     0         1
experiment_group
free_delivery    21098
control          20902
assigned_at
2026-09-28    42000
```

## orders.csv

```text
340,249 rows
                      type    null  distinct
order_id            object       0    336547
customer_id         object       0     40403
store_id            object       0        28
rider_id            object       0       240
city                object       0        13
created_at          object       0    333070
source_system       object       0         2
status              object       0         3
gmv                float64       0    105242
discount           float64       0      5120
delivery_fee       float64       0         3
promo_code          object  280899         2
promised_minutes     int64       0         2
delivered_minutes  float64   18921        24
is_test               bool       0         2
city
Bengaluru     80300
Mumbai        72839
Gurugram      42640
Hyderabad     42111
Bombay        15687
mumbai        15577
bengaluru     11624
Bangalore     11578
BLR           11501
Gurgaon        9228
gurugram       9088
hyderabad      9041
Hyd            9035
source_system
app           238025
legacy_pos    102224
status
DELIVERED    321328
REFUNDED      10128
CANCELLED      8793
delivery_fee
15.0    299102
0.0      26806
25.0     14341
promo_code
NaN        280899
SAVE15      53726
NIGHT15      5624
promised_minutes
10    307854
15     32395
delivered_minutes
9.0     35136
10.0    34259
8.0     33323
11.0    31365
7.0     29423
4.0     29079
12.0    26241
6.0     23431
13.0    20668
NaN     18921
5.0     17774
14.0    15175
15.0    10366
16.0     6746
17.0     3866
18.0     2219
19.0     1185
20.0      564
21.0      305
22.0      122
23.0       46
24.0       23
25.0        8
26.0        2
27.0        2
is_test
False    339332
True        917
Exact copies 1133, repeated IDs 3702
source_system            app  legacy_pos
created_at                              
0000-00-00 00:00:00   238025           0
0000-00-00T00:00:00Z       0      102224
             gmv  discount  delivery_fee  promised_minutes  delivered_minutes
status                                                                       
CANCELLED      0         0             0                 0                  0
DELIVERED      0         0             0                 0                  0
REFUNDED   10128         0             0                 0                  0
is_test    False  True 
order_id               
O#        329204      0
O#-R       10128      0
T#             0    917
is_test      False  True 
promo_code               
NIGHT15       5614     10
SAVE15       53565    161
none        280153    746
is_test   False  True 
store_id              
SBEN00    17566     49
SBEN01    17676     57
SBEN02    17527     50
SBEN03    17567     48
SBEN04    14773     38
SBEN05    14742     43
SBEN06    14830     37
SGUR00     9243     30
SGUR01     9278     20
SGUR02     9350     29
SGUR03     9206     28
SGUR04     7977     24
SGUR05     7825     26
SGUR06     7895     25
SHYD00     9020     13
SHYD01     9311     19
SHYD02     9245     30
SHYD03     9239     13
SHYD04     7688     24
SHYD05     7784     14
SHYD06     7767     20
SMUM00    15854     45
SMUM01    16112     37
SMUM02    15997     42
SMUM03    15871     38
SMUM04    13253     40
SMUM05    13218     34
SMUM06    13518     44
Refunds with -R matching a parent ID: 10128 of 10128
```

## questions.md

```text
# Zippto Night Owl: the 12 business questions

Definitions used in every question:
- **Night** = orders placed between 00:00 and 04:00 **IST**. Everything else is **day**.
- **Since launch** = orders placed on or after **28 September 2026, 00:00 IST** (night delivery launched in week 9).
- Answer on **cleaned** data: delivered orders only, duplicates, test orders and city spellings fixed, timestamps in IST. Refunds are separate negative rows linked by `order_id`.
- Costs come from `cost_sheet.json` and `cost_rider_by_hour.csv`.

Put each answer, with the query that produced it, in your answer table.

1. How many **delivered orders** are there after cleaning (all 16 weeks)?
2. What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities.
3. What **share of orders** since launch are night orders (%)?
4. What is the **average order value** (GMV) of night orders and of day orders since launch?
5. What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch?
6. What is the **contribution margin per order** for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?
7. Which **city** has the most negative contribution margin per night order?
8. What is the **night repeat rate**: of customers with at least one night order since launch, what % placed 2 or more?
9. What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch?
10. How many **duplicate order rows** did you remove?
11. How many **raw rows** have timestamps stamped in UTC?
12. Experiment: how many **night orders per assigned user** did the free-delivery group and the control group place since launch, and what is the % lift?

```

## README.md

```text
# Zippto Night Owl dataset (v1.1)

India AI Open, Round 2, Data Analyst (Build).

- `orders.csv`: about 340,000 raw order rows over 16 weeks (from 3 August 2026), with promo codes, delivery fees, promised and delivered minutes, refunds (negative rows, status REFUNDED) and real-world mess: duplicates, city spellings, UTC and IST timestamps mixed (`source_system`), test orders.
- `customers.csv`, `stores.csv`, `riders.csv`: dimensions.
- `experiment_assignment.csv`: each customer's group (`free_delivery` or `control`) for the night free-delivery experiment.
- `cost_sheet.json`, `cost_rider_by_hour.csv`: margin, packaging, night store and rider costs.
- `questions.md`: the 12 business questions and the definitions to use.

v1.1 adds `questions.md` and this README. The data files are unchanged from v1.

```

## riders.csv

```text
240 rows
            type  null  distinct
rider_id  object     0       240
city      object     0         4
city
Bengaluru    60
Mumbai       60
Gurugram     60
Hyderabad    60
```

## stores.csv

```text
store_id,city,night_enabled
SBEN00,Bengaluru,True
SBEN01,Bengaluru,True
SBEN02,Bengaluru,True
SBEN03,Bengaluru,True
SBEN04,Bengaluru,False
SBEN05,Bengaluru,False
SBEN06,Bengaluru,False
SMUM00,Mumbai,True
SMUM01,Mumbai,True
SMUM02,Mumbai,True
SMUM03,Mumbai,True
SMUM04,Mumbai,False
SMUM05,Mumbai,False
SMUM06,Mumbai,False
SGUR00,Gurugram,True
SGUR01,Gurugram,True
SGUR02,Gurugram,True
SGUR03,Gurugram,True
SGUR04,Gurugram,False
SGUR05,Gurugram,False
SGUR06,Gurugram,False
SHYD00,Hyderabad,True
SHYD01,Hyderabad,True
SHYD02,Hyderabad,True
SHYD03,Hyderabad,True
SHYD04,Hyderabad,False
SHYD05,Hyderabad,False
SHYD06,Hyderabad,False

```
Use the explicit test flag. Customers have no email or test field. Store and promo patterns alone do not establish test status.