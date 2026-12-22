CREATE OR REPLACE TABLE store_nights_spine AS
WITH dates AS (
 SELECT dt::DATE order_date_ist FROM generate_series(DATE '2026-09-28',
 (SELECT max(order_date_ist) FROM cleaned_delivered_orders),INTERVAL 1 DAY) t(dt)
)
SELECT s.store_id,s.city,d.order_date_ist,count(o.order_id) night_orders,
 max(k.night_store_cost_per_store_per_night_inr) store_cost
FROM cleaned_stores s CROSS JOIN dates d CROSS JOIN costs k
LEFT JOIN cleaned_delivered_orders o ON o.store_id=s.store_id
 AND o.order_date_ist=d.order_date_ist AND o.is_night AND o.is_post_launch
WHERE s.night_enabled GROUP BY ALL;

CREATE OR REPLACE TABLE post AS
WITH sales AS (
 SELECT o.city, o.store_id, o.customer_id, e.experiment_group arm,
 o.order_date_ist, o.order_hour_ist AS hr,
 IF(o.is_night,'Night','Day') band, 1 orders, o.gmv,o.refund_amount AS refund,
 o.net_gmv,o.discount,o.delivery_fee,o.delivered_minutes<=o.promised_minutes ontime,
 k.gross_margin_on_goods*(o.gmv-o.discount)+o.delivery_fee revenue,
 r.rider_cost_per_order rider, k.packaging_cost_per_order pack,
 IF(o.is_night,s.store_cost/s.night_orders,0) fixed
 FROM cleaned_delivered_orders o CROSS JOIN costs k
 LEFT JOIN cleaned_experiment e USING(customer_id)
 LEFT JOIN cost_rider_by_hour r ON r.hour=o.order_hour_ist
 LEFT JOIN store_nights_spine s ON o.store_id=s.store_id AND o.order_date_ist=s.order_date_ist
 WHERE o.is_post_launch
 UNION ALL BY NAME
 -- Idle costs have no assigned buyer. Spread over four hours only for hourly reporting.
 SELECT city,store_id,order_date_ist,h hr,'Night' band,0 orders,store_cost/4 fixed
 FROM store_nights_spine CROSS JOIN range(4) t(h) WHERE night_orders=0
)
SELECT *,1+(order_date_ist-DATE '2026-09-28')//7 AS week,
 IF(orders=1,revenue-rider-pack,0)-fixed cm FROM sales;

CREATE OR REPLACE VIEW assigned AS SELECT customer_id,experiment_group AS arm FROM cleaned_experiment;
CREATE OR REPLACE TEMP VIEW waterfall AS
SELECT city,band,hr,sum(orders)::BIGINT AS orders,sum(gmv) AS gross_gmv,
 sum(refund) AS refunds,sum(net_gmv) AS net_gmv_total,sum(discount) AS discounts,
 sum(delivery_fee) AS fees,sum(revenue) AS net_revenue,sum(rider) AS rider_cost,
 sum(pack) AS packaging,sum(fixed) AS store_cost,sum(cm) AS contribution,
 avg(gmv) AS aov,avg(discount) discount_per_order,avg(delivery_fee) fee_per_order,
 avg(revenue) revenue_per_order,avg(rider) rider_per_order,avg(pack) pack_per_order,
 sum(fixed)/nullif(sum(orders),0) store_per_order,sum(cm)/nullif(sum(orders),0) cm_per_order
FROM post GROUP BY GROUPING SETS ((band),(city,band),(hr));
CREATE OR REPLACE TABLE unit_econ_by_hour_band AS SELECT * EXCLUDE(city,hr) FROM waterfall WHERE city IS NULL AND band IS NOT NULL ORDER BY band;
CREATE OR REPLACE TABLE unit_econ_by_city_hour_band AS SELECT * EXCLUDE(hr) FROM waterfall WHERE city IS NOT NULL ORDER BY city,band;
-- Preserve hours with no deliveries. Totals are zero and per-order ratios undefined.
CREATE OR REPLACE TABLE unit_econ_by_hour_24 AS
SELECT h.hr,coalesce(w.orders,0) orders,coalesce(gross_gmv,0) gross_gmv,
 coalesce(refunds,0) refunds,coalesce(net_gmv_total,0) net_gmv_total,
 coalesce(discounts,0) discounts,coalesce(fees,0) fees,coalesce(net_revenue,0) net_revenue,
 coalesce(rider_cost,0) rider_cost,coalesce(packaging,0) packaging,
 coalesce(store_cost,0) store_cost,coalesce(contribution,0) contribution,
 aov,discount_per_order,fee_per_order,revenue_per_order,rider_per_order,pack_per_order,
 store_per_order,cm_per_order
FROM range(24) h(hr) LEFT JOIN waterfall w ON h.hr=w.hr ORDER BY h.hr;
