import duckdb

def verify(db):
    split=db.sql("""select status,count(*),count(distinct order_id),count(*)-count(distinct order_id)
        from raw_orders group by status order by status""").fetchall()
    formats=db.sql("""select source_system,regexp_replace(created_at,'[0-9]','9','g') pattern,
        count(*) from raw_orders group by all order by 1,2""").fetchall()
    if split!=[('CANCELLED',8793,8691,102),('DELIVERED',321328,317851,3477),('REFUNDED',10128,10005,123)]:
        raise ValueError(split)
    if formats!=[('app','9999-99-99 99:99:99',238025),('legacy_pos','9999-99-99T99:99:99Z',102224)]:
        raise ValueError(formats)
    print('Status, raw, unique, copies',split,'Clock formats',formats)
    def check(sql,expected=0):
        result=db.execute(sql).fetchone()[0]
        if result!=expected:raise ValueError((sql,result,expected))
    for table,key in [('cleaned_customers','customer_id'),('cleaned_experiment','customer_id'),('cleaned_riders','rider_id'),('cleaned_stores','store_id'),('cost_rider_by_hour','hour'),('cleaned_all_orders','order_id'),('cleaned_delivered_orders','order_id')]:
        check(f'SELECT count(*)-count(distinct {key}) FROM {table}')
    check('SELECT count(*) FROM cleaned_experiment FULL JOIN cleaned_customers USING(customer_id) WHERE experiment_group IS NULL OR signup_date IS NULL')
    check('SELECT count(*) FROM cleaned_delivered_orders',316981)
    check('SELECT count(*) FROM cleaned_all_orders',325642)
    check('SELECT count(distinct city) FROM cleaned_all_orders',4)
    check("""SELECT count(*) FROM cleaned_all_orders o LEFT JOIN cleaned_stores s USING(store_id)
        WHERE o.city IS NULL OR o.city IS DISTINCT FROM s.city OR o.is_test IS NOT FALSE OR order_ts_ist IS NULL""")
    check("""SELECT count(*) FROM raw_orders r JOIN cleaned_all_orders c USING(order_id)
        WHERE c.order_ts_ist IS DISTINCT FROM CASE WHEN ends_with(created_at,'Z')
        THEN timezone('Asia/Kolkata',created_at::TIMESTAMPTZ) ELSE created_at::TIMESTAMP END""")
    check("SELECT count(*) FROM raw_orders WHERE (gmv<0)<>(status='REFUNDED') OR (status='REFUNDED')<>ends_with(order_id,'-R')")
    check("""WITH original AS (SELECT DISTINCT order_id, -gmv amount FROM raw_orders WHERE status='REFUNDED' AND NOT is_test)
        SELECT count(*) FROM original FULL JOIN (SELECT * FROM cleaned_delivered_orders WHERE refund_amount>0) c
        ON original.order_id=c.order_id||'-R' WHERE amount IS DISTINCT FROM refund_amount""")
    check('SELECT sum(refund_amount)*100 FROM cleaned_all_orders',337455345)
    check("SELECT count(*) FROM cleaned_all_orders WHERE refund_amount>0 AND status='DELIVERED'",10005)
    check("SELECT count(*) FROM cleaned_all_orders WHERE refund_amount>0 AND status<>'DELIVERED'")
    check('SELECT count(*) FROM dq_metrics WHERE raw_rows=340249 AND raw_utc_rows=102224 AND duplicate_rows_removed=3702',1)
    check("SELECT rows_affected FROM dq_audit WHERE step_num=6",3702)
    print(db.sql('FROM dq_audit').df().to_string(index=False))
    print(db.sql('FROM dq_metrics').df().to_string(index=False))
    print('Verified 316,981 deliveries')
if __name__=='__main__':
    verify(duckdb.connect('data/processed/zippto.duckdb',read_only=True))
