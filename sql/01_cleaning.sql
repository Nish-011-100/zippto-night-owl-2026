CREATE OR REPLACE TABLE cleaned_customers AS FROM read_csv_auto('data/raw/customers.csv');
CREATE OR REPLACE TABLE cleaned_stores AS FROM read_csv_auto('data/raw/stores.csv');
CREATE OR REPLACE TABLE cleaned_riders AS FROM read_csv_auto('data/raw/riders.csv');
CREATE OR REPLACE TABLE cleaned_experiment AS FROM read_csv_auto('data/raw/experiment_assignment.csv');
CREATE OR REPLACE TABLE cost_rider_by_hour AS FROM read_csv_auto('data/raw/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE costs AS FROM read_json_auto('data/raw/cost_sheet.json');
CREATE OR REPLACE TABLE raw_orders AS FROM read_csv('data/raw/orders.csv',
 types={'created_at':'VARCHAR','gmv':'DECIMAL(14,2)','discount':'DECIMAL(14,2)','delivery_fee':'DECIMAL(14,2)'});
CREATE OR REPLACE TABLE dq_metrics AS
SELECT count(*) raw_rows, countif(ends_with(created_at,'Z')) raw_utc_rows,
 count(*)-count(distinct order_id) duplicate_rows_removed FROM raw_orders;

CREATE TEMP TABLE localized AS
SELECT o.* EXCLUDE(city,created_at,source_system), s.city, o.city AS original_city,
 replace(rtrim(created_at,'Z'),'T',' ')::TIMESTAMP AS wall_time,
 CASE WHEN ends_with(created_at,'Z') THEN wall_time + INTERVAL '330 minutes'
 ELSE wall_time END order_ts_ist
FROM raw_orders o LEFT JOIN cleaned_stores s USING(store_id);

-- DISTINCT across the entire normalized record. Conflicting versions fail verification.
CREATE TEMP TABLE events AS SELECT DISTINCT * EXCLUDE(original_city,wall_time) FROM localized;
CREATE OR REPLACE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, -sum(gmv) AS refund_amount
FROM events WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;
CREATE OR REPLACE TABLE cleaned_all_orders AS
SELECT e.*, coalesce(r.refund_amount,0) refund_amount, e.gmv-coalesce(r.refund_amount,0) net_gmv,
 order_ts_ist::DATE order_date_ist, hour(order_ts_ist) order_hour_ist,
 hour(order_ts_ist)<4 is_night, order_ts_ist>=TIMESTAMP '2026-09-28 00:00:00' is_post_launch
FROM events e LEFT JOIN refunds r USING(order_id)
WHERE NOT is_test AND status<>'REFUNDED';
CREATE OR REPLACE TABLE cleaned_delivered_orders AS FROM cleaned_all_orders WHERE status='DELIVERED';

CREATE OR REPLACE TABLE dq_audit AS
WITH totals AS (
 SELECT raw_rows n,raw_utc_rows u,(SELECT count(*) FROM events) e,
 (SELECT count(*) FROM events WHERE NOT is_test) real_n,
 (SELECT count(*) FROM cleaned_all_orders) parents,
 (SELECT count(*) FROM cleaned_delivered_orders) delivered FROM dq_metrics)
SELECT step_num,issue,detection_rule,rows_affected,fix_applied,rows_before,rows_after
FROM totals,LATERAL (VALUES
 (1,'UTC','Z suffix',u,'Add 330 minutes',n,n),
 (2,'Date shift','IST date differs',(SELECT countif(wall_time::DATE<>order_ts_ist::DATE) FROM localized),'Use IST date',n,n),
 (3,'Launch shift','Crosses Sep 28',(SELECT countif(wall_time < TIMESTAMP '2026-09-28' AND order_ts_ist>=TIMESTAMP '2026-09-28') FROM localized),'Use IST launch',n,n),
 (4,'Band shift','Hour crosses night cutoff',(SELECT countif((hour(wall_time)<4)<>(hour(order_ts_ist)<4)) FROM localized),'Use IST hour',n,n),
 (5,'City aliases','Store city differs',(SELECT countif(original_city<>city) FROM localized),'Use store dimension',n,n),
 (6,'Duplicate events','Identical after normalization',n-e,'Keep one including refund IDs',n,e),
 (7,'Tests','is_test',e-real_n,'Exclude',e,real_n),
 (8,'Refunds','REFUNDED with -R suffix',real_n-parents,'Attach to original sale',real_n,parents),
 (9,'Cancellations','CANCELLED',parents-delivered,'Keep delivered',parents,delivered),
 (10,'Baseline','Before launch',(SELECT countif(NOT is_post_launch) FROM cleaned_delivered_orders),'Retain separately for balance',delivered,(SELECT countif(is_post_launch) FROM cleaned_delivered_orders))
) v(step_num,issue,detection_rule,rows_affected,fix_applied,rows_before,rows_after)
ORDER BY 1;
