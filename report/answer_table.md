# Delivered orders | INR | Launch onward unless noted

Q6 and Q7 use the costed delivery ledger from sql/02_unit_economics.sql, including any idle store costs.

| # | Question | Answer | Exact DuckDB SQL |
|---|---|---|---|
| 1 | Delivered orders, all weeks | 316,981 | `SELECT count(*) AS deliveries FROM cleaned_delivered_orders;` |
| 2 | Net GMV ranked by city | Bengaluru 32,123,771.74<br>Mumbai 29,164,027.49<br>Gurugram 17,017,372.66<br>Hyderabad 16,815,852.52 | `SELECT city,sum(gmv-refund_amount) AS net FROM cleaned_delivered_orders WHERE is_post_launch GROUP BY city ORDER BY net DESC;` |
| 3 | Night share (%) | 16.89% | `SELECT 100.0*avg(is_night::INT) AS night_pct FROM cleaned_delivered_orders WHERE is_post_launch;` |
| 4 | AOV | Day 575.30<br>Night 475.08 | `SELECT IF(is_night,'Night','Day') band,avg(gmv) aov FROM cleaned_delivered_orders WHERE is_post_launch GROUP BY band ORDER BY band;` |
| 5 | On time (%) | Day 66.58<br>Night 80.31 | `SELECT IF(is_night,'Night','Day') band,100*avg((delivered_minutes<=promised_minutes)::INT) on_time_pct FROM cleaned_delivered_orders WHERE is_post_launch GROUP BY band ORDER BY band;` |
| 6 | Contribution per order | Day 97.17<br>Night -21.52 | `SELECT band,sum(cm)/sum(orders) AS margin FROM post GROUP BY band ORDER BY band;` |
| 7 | Lowest night contribution per order | Hyderabad -52.14 | `SELECT city,sum(cm)/sum(orders) AS margin FROM post WHERE band='Night' GROUP BY city ORDER BY margin LIMIT 1;` |
| 8 | Night buyers with 2+ night orders (%) | 85.72% | `SELECT 100*avg((n>=2)::INT) repeat_pct FROM (SELECT customer_id,count(*) n FROM cleaned_delivered_orders WHERE is_post_launch AND is_night GROUP BY customer_id);` |
| 9 | Refunds / GMV (%) | Day 1.81<br>Night 2.72 | `SELECT IF(is_night,'Night','Day') band,100*sum(refund_amount)/sum(gmv) AS refund_pct FROM cleaned_delivered_orders WHERE is_post_launch GROUP BY band ORDER BY band;` |
| 10 | Repeated rows | 3,702 (3,579 sales and cancellations + 123 refunds) | `SELECT duplicate_rows_removed FROM dq_metrics;` |
| 11 | UTC rows | 102,224 | `SELECT raw_utc_rows FROM dq_metrics;` |
| 12 | Night orders per assignment and lift (%) | control 0.650129, free_delivery 0.746706, lift +14.85% | `WITH users AS (SELECT e.customer_id,e.experiment_group arm,count(o.order_id) n FROM cleaned_experiment e LEFT JOIN cleaned_delivered_orders o ON e.customer_id=o.customer_id AND o.is_post_launch AND o.is_night GROUP BY ALL), rates AS (SELECT arm,avg(n) r FROM users GROUP BY arm) SELECT arm,r,100*(r/(SELECT r FROM rates WHERE arm='control')-1) lift FROM rates ORDER BY arm;` |
