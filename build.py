import subprocess,sys

import pandas as pd, numpy as np, duckdb
from scipy.stats import norm,binomtest,chi2_contingency
for script in ['run_unit_economics','run_12_questions','experiment_analysis','verify_phase2_4']:
    subprocess.run([sys.executable,f'src/{script}.py'],check=True)
db=duckdb.connect('data/processed/zippto.duckdb',read_only=True)
a=db.sql('from assigned').df().set_index('customer_id').arm
c=db.sql('from cleaned_customers').df().set_index('customer_id')
f=db.sql('from post').df()
d=db.sql('select customer_id,0 as week from cleaned_delivered_orders where not is_post_launch').df()
def users(df,col='orders'):
 return df.groupby('customer_id')[col].sum().reindex(a.index,fill_value=0)
x=f[f.orders==1]
y=x[x.band=='Night']
o=users(y)
b=o.gt(0).astype(int)
pre=d[d.week<=0].groupby('customer_id').size().reindex(a.index,fill_value=0)
day=users(x[x.band=='Day'])
print('balance',a.value_counts(),binomtest(int((a=='control').sum()),len(a)).pvalue,chi2_contingency(pd.crosstab(a,c.city))[1])
assert o.sum()==29343 and day.sum()==144383
print('repeat',b.sum(),(o>=2).sum(),pd.DataFrame(dict(pre=pre,day=day)).groupby(b).mean())
rows=[]
def test(label,v,w=None,scale=1):
 if w is None:w=pd.Series(1.,index=a.index)
 estimates=[];var=[]
 for arm in ['control','free_delivery']:
  u=v[a==arm]*scale
  h=w[a==arm]
  m=u.sum()/h.sum()
  estimates.append(m)
  var.append(((u-m*h)/h.mean()).var()/len(h))
 l,r=estimates
 delta=r-l
 se=np.sqrt(sum(var))
 rows.append([label,l,r,delta,delta-1.96*se,delta+1.96*se,2*norm.sf(abs(delta/se))])
 if label=='Orders/user':
  print('lift CI',100*(np.exp(np.log(r/l)+np.array([-1,1])*1.96*np.sqrt(sum(np.array(var)/np.square(estimates))))-1))
test('Pre orders',pre)
test('Conversion %',b,scale=100)
test('Orders/user',o)
test('Orders/buyer',o,b)
test('AOV',users(y,'gmv'),o)
test('CM/order',users(y,'cm'),o)
test('CM/user',users(y,'cm'))
test('Before fixed',users(y,'cm')+users(y,'fixed'))
test('Day orders',day)
test('Total CM/user',users(x,'cm'))
for i in range(1,9):test('Week '+str(i),users(y[y.week==i]))
test('Late - early',(o-2*users(y[y.week<=4]))/4)
res=pd.DataFrame(rows,columns='metric control free delta low high p'.split())
print(res.to_string(index=False))
res.to_csv('effects.csv',index=False)
print(y.groupby('week').size(),y.groupby('week').size().std())




