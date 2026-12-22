from pathlib import Path
import duckdb
folder=Path('dashboard/data')
folder.mkdir(exist_ok=True,parents=True)
db=duckdb.connect('data/processed/zippto.duckdb')
db.execute("""
CREATE OR REPLACE TEMP TABLE ledger AS
SELECT city,store_id,arm,week+8 wk,hr,band,orders,gmv,net_gmv,discount,delivery_fee,revenue,rider,pack,fixed,cm,ontime FROM post
UNION ALL
SELECT o.city,o.store_id,e.experiment_group,1+(order_date_ist-DATE '2026-08-03')//7,
 order_hour_ist,'Day',1,gmv,net_gmv,discount,delivery_fee,
 gross_margin_on_goods*(gmv-discount)+delivery_fee AS rev,rider_cost_per_order,
 packaging_cost_per_order,0,rev-rider_cost_per_order-packaging_cost_per_order,
 delivered_minutes<=promised_minutes
FROM cleaned_delivered_orders o JOIN cleaned_experiment e USING(customer_id)
JOIN cost_rider_by_hour r ON r.hour=o.order_hour_ist CROSS JOIN costs WHERE NOT is_post_launch;
CREATE OR REPLACE TABLE dashboard_metrics AS
SELECT city,arm,wk,hr,band,sum(orders)::INT n,sum(gmv) gross,sum(net_gmv) net,
 sum(discount) discount,sum(delivery_fee) fees,sum(revenue) revenue,sum(rider) rider,
 sum(pack) pack,sum(fixed) fixed,sum(cm) cm,sum(ontime::INT)::INT timely
FROM ledger GROUP BY ALL ORDER BY 1,2,3,4;
CREATE OR REPLACE TABLE dashboard_stores AS
SELECT city,store_id,arm,wk,band,sum(orders)::INT n,sum(cm) cm
FROM ledger GROUP BY ALL ORDER BY 1,2,3,4,5;
CREATE OR REPLACE TABLE dashboard_calendar AS
SELECT city,store_id,order_date_ist,9+(order_date_ist-DATE '2026-09-28')//7 wk,night_orders,store_cost
FROM store_nights_spine ORDER BY 1,2,3;
-- Count each buyer once per contiguous window and every combination of night hours.
CREATE OR REPLACE TABLE dashboard_repeat AS
WITH windows AS (
 SELECT lo,hi,mask FROM range(9,17) a(lo),range(9,17) b(hi),range(1,16) c(mask) WHERE lo<=hi
), buyers AS (
 SELECT city,arm,lo,hi,mask,customer_id,count(*) n FROM post
 JOIN windows ON week+8 BETWEEN lo AND hi AND (mask & (1::BIGINT << hr))>0
 WHERE band='Night' AND orders=1 GROUP BY ALL
)
SELECT city,arm,lo,hi,mask,count(*) buyers,countif(n>=2) repeaters FROM buyers
GROUP BY ALL ORDER BY 1,2,3,4,5;
""")
assert db.sql('select count(distinct customer_id) from post').fetchone()==db.sql('select count(*) from (select distinct customer_id,city,arm from post)').fetchone()
assert db.sql('select sum(n) from dashboard_metrics').fetchone()[0]==316981
assert db.sql('select sum(buyers),sum(repeaters) from dashboard_repeat where lo=9 and hi=16 and mask=15').fetchone()==(8968,7687)
for name in ['metrics','stores','calendar','repeat']:
    df=db.sql('from dashboard_'+name).df()
    print(name,len(df))
    df.to_csv(folder/(name+'.csv'),index=False,float_format='%.8f')

