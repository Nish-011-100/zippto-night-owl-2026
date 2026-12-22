# What AI got right and wrong

## Where AI helped

AI drafted the DuckDB cleaning and store-calendar SQL, built the 5,000-replicate user bootstrap and assembled the Streamlit filters, charts and read-only question templates. The source cost sheet determined the accounting formula. The randomized assignment determined the comparison population.

## A join that erased the buyers

The initial AI implementation replaced customer IDs with dashboard codes before matching experiment assignments. It reported zero buyers while an independent SQL count showed 29,343 night deliveries. The corrected pipeline joins on original keys inside DuckDB and publishes only aggregate results. The two arms reconcile to 13,589 and 15,754 orders.

## Independent checks

A separate scan of all 340,249 rows in the original ZIP checked timestamp formats, repeated IDs and refund suffixes. All 10,005 unique refunds matched delivered parents. Deduplication prevented INR 40,235.69 in excess refund deductions.

The calendar cross-check found 16 stores x 56 dates = 896 store-nights and INR 2,060,800 of costs. A missing-hour test caught an early aggregation that dropped 04:00 and 05:00. Both now show zero orders and undefined unit margins.

The verification scripts compare all 12 answers, reconcile the city totals, check margins and assigned-user lift, and reject non-finite confidence intervals. Dashboard tests compare filtered cards with SQL and exercise the four sample questions.

## A judgment that remains uncertain

The seasonal trend forecast missed the final two weeks by 23.60 orders per day on average. Repeating the previous week did better at 19.36. With only eight observed weeks and a proposed price change, neither model can establish demand after the waiver ends.
