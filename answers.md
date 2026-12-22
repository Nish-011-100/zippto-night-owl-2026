| # | Answer (INR) | DuckDB query |
|---|---|---|
| 1 | Clean deliveries  -  316,981 | `SELECT count(*) FROM cleaned_delivered_orders;` |
| 2 | Net GMV  -  1 Bengaluru 32,123,771.74     2 Mumbai 29,164,027.49     3 Gurugram 17,017,372.66     4 Hyderabad 16,815,852.52 | `SELECT city,round(sum(gmv-refund),2) AS net FROM post GROUP BY city ORDER BY net DESC;` |
| 3 | Night share  -  16.89% | `SELECT 100.0*sum(orders*(band='Night')::INT)/sum(orders) FROM post;` |
| 4 | AOV  -  Night 475.08    Day 575.30 | `SELECT band,avg(gmv) FROM post GROUP BY band;` |
| 5 | On time  -  Night 80.31%    Day 66.58% | `SELECT band,100*avg(ontime::INT) FROM post GROUP BY band;` |
| 6 | CM per order  -  Night -21.52    Day 97.17 | `SELECT band,sum(cm)/sum(orders) FROM post GROUP BY band;` |
| 7 | Lowest night CM  -  Hyderabad -52.14 | `SELECT city,sum(cm)/sum(orders) AS margin FROM post WHERE band='Night' GROUP BY city ORDER BY margin LIMIT 1;` |
| 8 | Night repeat  -  85.72% | `SELECT 100*avg((n>=2)::INT) FROM (SELECT customer_id,count(*) n FROM post WHERE band='Night' AND orders=1 GROUP BY customer_id);` |
| 9 | Refunds / GMV  -  Night 2.72%    Day 1.81% | `SELECT band,100*sum(refund)/sum(gmv) FROM post GROUP BY band;` |
| 10 | Duplicates removed  -  3,702 | `SELECT duplicate_rows_removed FROM dq_metrics;` |
| 11 | UTC raw rows  -  102,224 | `SELECT raw_utc_rows FROM dq_metrics;` |
| 12 | Orders per assignment  -  Free 0.746706    Control 0.650129    Lift +14.85% | `WITH rates AS (SELECT a.arm,count(p.customer_id)*1.0/count(distinct a.customer_id) r FROM assigned a LEFT JOIN post p ON a.customer_id=p.customer_id AND p.band='Night' GROUP BY a.arm) SELECT arm,r,100*(r/(SELECT r FROM rates WHERE arm='control')-1) lift FROM rates;` |
