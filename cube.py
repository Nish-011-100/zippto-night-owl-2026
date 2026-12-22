import pandas as pd
from itertools import combinations
d=pd.read_parquet('data/processed/facts.parquet')
out=[]
for loc in [[],['city'],['city','store_id']]:
 for i in range(4):
  for extra in combinations(['week','band','arm'],i):
   keys=['scope']+loc+list(extra)
   g=d.assign(scope='All').groupby(keys)
   t=g.agg(Orders=('gmv','size'),GMV=('gmv','sum'),AOV=('gmv','mean'),CM=('cm','mean'),Time=('ontime','mean'))
   t['Repeat']=g.customer_id.value_counts().ge(2).groupby(level=list(range(len(keys)))).mean()*100
   t.Time*=100
   out.append(t.reset_index())
a=pd.concat(out,ignore_index=True)
a.week=a.week.astype('Int64').astype('string')
a.fillna('All').round(6).to_csv('summary.csv',index=False)
print(len(a),a.Orders.min(),a.iloc[0])

