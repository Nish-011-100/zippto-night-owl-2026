import duckdb
import numpy as np
from scipy.stats import t
db=duckdb.connect('data/processed/zippto.duckdb',read_only=True)
y=db.sql("select week,sum(orders) n from post where band='Night' group by week order by week").df().n.to_numpy()
for window in [1,2,4]:
    errs=[abs(y[i]-y[i-window:i].mean()) for i in range(4,8)]
    print(window,errs,np.mean(errs))
# Fixed four-week planning baseline, Student prediction interval for one new week.
recent=y[-4:]
width=t.ppf(.975,3)*recent.std(ddof=1)*np.sqrt(1.25)
print('weekly interval',recent.mean()+np.array([-width,width]))
u=db.sql("""select customer_id,arm,count(week) n from assigned left join
(select customer_id,week from post where band='Night') using(customer_id)
group by customer_id,arm order by customer_id""").df()
# Randomization inference under the sharp null, preserving the observed treatment count.
rng=np.random.default_rng(2026)
n=u.n.to_numpy()
k=sum(u.arm=='free_delivery')
observed=u.groupby('arm').n.mean().diff().iloc[-1]
hits=0
for i in range(9999):
    shuffled=rng.permutation(n)
    hits+=abs(shuffled[:k].mean()-shuffled[k:].mean())>=abs(observed)-1e-12
print('permutation p',(hits+1)/10000)
