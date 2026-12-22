# AI judgment and verification

AI helped write the profiling, SQL transformations, uncertainty estimates and dashboard. The supplied cost sheet and business definitions determine the accounting choices.

| Decision or mistake | Evidence checked | Resolution |
|---|---|---|
| The initial AI experiment code anonymized keys before joining assignment. It returned zero buyers. | The independent SQL counts were 13,589 control and 15,754 free. | Export a copy only after joining. Assert the full 29,343 night and 144,383 day orders. |
| Reconciling to all raw refunds would double count INR 40,235.69. | 10,128 raw negative events become 10,005 distinct refunds. The raw magnitude is INR 3,414,789.14. | Match each unique refund against its delivered parent and reconcile INR 3,374,553.45 to the cent. |
| Exact copies miss 2,569 events. | 1,133 exact copies versus 3,702 after store mapping and clock normalization. | Retain distinct normalized events and fail on conflicting parent IDs. Cross-check the fixed offset against Asia/Kolkata. |
| Promo codes might identify tests. | Each promo also appears on legitimate orders. | Use the explicit flag only. |
| The four-week average might be the best forecast. | Rolling one-week errors averaged 89.1 orders vs 55 for the previous week. | Disclose the simpler alternative and limited validation horizon. |

The migration reproduced all 12 original answers, 2,349 aggregate dashboard rows and the effects table. Matching a prior release tests consistency. It does not independently validate the business assumptions or the evaluator's answer key.

## Phase 2–4 checks

The complete calendar contains 16 enabled stores over 56 nights. Zero of 896 store-nights were idle, including zero in each city. Cost per night order was INR 70.231401 with all nights and INR 70.231401 using active nights only, a difference of INR 0.00. The supplied sheet specifies no platform fee. The first hourly aggregation missed hours 04 and 05, which had zero deliveries. A 24-hour calendar now retains both with zero totals and undefined per-order amounts.

The original balance checks missed a 2.95-day tenure gap. Adding tenure, prior orders, prior GMV and city to the sensitivity model changed the primary difference from 0.09658 to 0.09678 orders per assignment.

## Final review

A left join returned null counts for 1,666 assigned users with no deliveries. The first halo export failed its finite-value check. Explicit zero filling restored all 42,000 users including 33,032 non-adopters. The recalculated day count reconciles to 144,383. Repeat use cannot establish organic retention. The conversion interval includes zero but does not prove a zero effect.
