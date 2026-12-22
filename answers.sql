SELECT count(*) FROM cleaned_delivered_orders;
SELECT city,round(sum(gmv-refund),2) AS net FROM post GROUP BY city ORDER BY net DESC;
SELECT 100.0*sum(orders*(band='Night')::INT)/sum(orders) FROM post;
SELECT band,avg(gmv) FROM post GROUP BY band;
SELECT band,100*avg(ontime::INT) FROM post GROUP BY band;
SELECT band,sum(cm)/sum(orders) FROM post GROUP BY band;
SELECT city,sum(cm)/sum(orders) AS margin FROM post WHERE band='Night' GROUP BY city ORDER BY margin LIMIT 1;
SELECT 100*avg((n>=2)::INT) FROM (SELECT customer_id,count(*) n FROM post WHERE band='Night' AND orders=1 GROUP BY customer_id);
SELECT band,100*sum(refund)/sum(gmv) FROM post GROUP BY band;
SELECT duplicate_rows_removed FROM dq_metrics;
SELECT raw_utc_rows FROM dq_metrics;
WITH rates AS (SELECT a.arm,count(p.customer_id)*1.0/count(distinct a.customer_id) r FROM assigned a LEFT JOIN post p ON a.customer_id=p.customer_id AND p.band='Night' GROUP BY a.arm) SELECT arm,r,100*(r/(SELECT r FROM rates WHERE arm='control')-1) lift FROM rates;

