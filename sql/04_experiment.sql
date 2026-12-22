-- Keep a row for every assignment and a zero in every inactive week.
CREATE OR REPLACE TABLE experiment_users AS
WITH pre AS (
 SELECT customer_id,count(*) pre_orders,sum(gmv) pre_gmv
 FROM cleaned_delivered_orders WHERE NOT is_post_launch GROUP BY customer_id
), nights AS (
 SELECT customer_id,sum(gmv) basket,sum(cm) contribution,sum(fixed) allocated,
 countif(week=1) w1,countif(week=2) w2,countif(week=3) w3,countif(week=4) w4,
 countif(week=5) w5,countif(week=6) w6,countif(week=7) w7,countif(week=8) w8
 FROM post WHERE band='Night' AND orders=1 GROUP BY customer_id
)
SELECT e.customer_id,e.experiment_group arm,c.city,DATE '2026-09-28'-c.signup_date tenure,
 coalesce(pre_orders,0) pre_orders,coalesce(pre_gmv,0) pre_gmv,
 coalesce(basket,0) basket,coalesce(contribution,0) contribution,coalesce(allocated,0) allocated,
 coalesce(w1,0) w1,coalesce(w2,0) w2,coalesce(w3,0) w3,coalesce(w4,0) w4,
 coalesce(w5,0) w5,coalesce(w6,0) w6,coalesce(w7,0) w7,coalesce(w8,0) w8
FROM cleaned_experiment e JOIN cleaned_customers c USING(customer_id)
LEFT JOIN pre USING(customer_id) LEFT JOIN nights USING(customer_id) ORDER BY e.customer_id;
CREATE OR REPLACE VIEW fee_compliance AS
SELECT arm,count(*) deliveries,min(delivery_fee) min_fee,max(delivery_fee) max_fee,
 countif(delivery_fee IS DISTINCT FROM IF(arm='control',25,0)) deviations
FROM post WHERE band='Night' AND orders=1 GROUP BY arm;
