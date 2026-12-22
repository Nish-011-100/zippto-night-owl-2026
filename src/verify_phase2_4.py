from pathlib import Path
import duckdb,json,math
base=Path('data/processed')
q=json.loads((base/'q1_to_q12.json').read_text())
exp=json.loads((base/'experiment_results.json').read_text())
def finite(x):
    if isinstance(x,dict):
        for k,v in x.items():
            finite(v)
            if k=='p' or k.endswith('_p'):assert 0<=v<=1,k
            if k.endswith('ci'):assert len(v)==2 and v[0]<=v[1],k
    elif isinstance(x,list):
        for v in x:finite(v)
    elif isinstance(x,(int,float)):assert math.isfinite(x)
finite(exp)
assert exp['replicates']==5000 and len(exp['weekly'])==8 and len(exp['effects'])==6
with duckdb.connect(str(base/'zippto.duckdb'),read_only=True) as db:
    assert [next(iter(q[f'Q{i}'][0].values())) for i in (1,10,11)]==[316981,3702,102224]
    print('Q1, Q10, Q11 locked')
    margins=dict(db.sql('select band,cm_per_order from unit_econ_by_hour_band').fetchall())
    assert len(q['Q6'])==len(margins)==2
    for item in q['Q6']:
        assert round(margins[item['band']],4)==round(item['margin'],4)
    print('Q6',margins)
    expected=db.sql('select sum(net_gmv) from cleaned_delivered_orders where is_post_launch').fetchone()[0]
    assert sum(round(v['net']*100) for v in q['Q2'])==int(expected*100)
    print('Q2 reconciled',expected)
    effect=next(v for v in exp['effects'] if v['metric']=='orders_per_user')
    assert {v['arm'] for v in q['Q12']}=={'control','free_delivery'}
    for v in q['Q12']:
        key='free' if v['arm']=='free_delivery' else 'control'
        assert round(v['r'],4)==round(effect[key],4)
        assert round(v['lift'],4)==round(effect['lift_pct'] if key=='free' else 0,4)
    print('Q12',q['Q12'],'and finite experiment checks passed')
    for suffix,rows in [('hour_24',24),('hour_band',2),('city_hour_band',8)]:
        count,n,cm=db.sql(f'select count(*),sum(orders),sum(contribution) from unit_econ_by_{suffix}').fetchone()
        assert count==rows and n==173726 and abs(cm-db.sql('select sum(cm) from post').fetchone()[0])<.001
