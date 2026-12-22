# Counting copies and converting clocks

## Refunds and duplicate events

| Raw status | Rows | Unique event IDs | Extra copies |
|---|---:|---:|---:|
| Delivered | 321,328 | 317,851 | 3,477 |
| Cancelled | 8,793 | 8,691 | 102 |
| Refunded | 10,128 | 10,005 | 123 |
| Total | 340,249 | 336,547 | 3,702 |

Q10 includes 3,579 non-refund copies and 123 refund copies. Parent IDs and refund IDs are distinct. All 10,005 refund IDs strip to delivered parents, with zero cancelled or missing parents. The 123 copies would overstate refunds by INR 40,235.69. The retained amount is INR 3,374,553.45.

## Timestamp scan

| Source | Exact pattern | Raw rows | Action |
|---|---|---:|---|
| app | YYYY-MM-DD HH:MM:SS | 238,025 | Keep local clock |
| legacy_pos | YYYY-MM-DDTHH:MM:SSZ | 102,224 | Add 330 minutes |
| Other offsets, formats or nulls | Including +00:00 | 0 | Stop on unexpected input |

Q11 uses untouched raw rows. The format check runs before downstream analysis. Of the raw clocks, 10,423 cross midnight, 201 cross launch and 17,710 change band. These counts overlap.
