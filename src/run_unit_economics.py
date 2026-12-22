from pathlib import Path
import duckdb
from verify_phase1 import verify
out=Path('data/processed')
with duckdb.connect(str(out/'zippto.duckdb')) as db:
    verify(db)
    db.begin()
    db.execute(Path('sql/02_unit_economics.sql').read_text())
    assert db.sql('select count(*) from post where cm is null or (orders=1 and arm is null)').fetchone()[0]==0
    stats=db.sql("""select coalesce(city,'Total') market,count(*) nights,countif(night_orders=0) idle,
        sum(store_cost)/sum(night_orders) with_idle,
        sum(if(night_orders>0,store_cost,0))/sum(night_orders) active_only
        from store_nights_spine group by rollup(city) order by 1""").df()
    stats['delta']=stats.with_idle-stats.active_only
    print(stats.to_string(index=False))
    assert db.sql('select abs((select sum(fixed) from post)-sum(store_cost))<0.001 from store_nights_spine').fetchone()[0]
    db.commit()
    Path('report').mkdir(exist_ok=True)
    stats.to_csv('report/store_nights.csv',index=False)
    for suffix in ['hour_band','city_hour_band','hour_24']:
        name='unit_econ_by_'+suffix
        table=db.sql('from '+name).df()
        for folder in [out,Path('report')]:
            table.to_csv(folder/(name+'.csv'),index=False,float_format='%.6f')
    db.execute("COPY (SELECT * EXCLUDE(customer_id),dense_rank() over(order by customer_id) customer_id FROM post) TO 'data/processed/facts.parquet' (FORMAT PARQUET)")
