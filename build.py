import pandas as pd, numpy as np, json, sqlite3
from scipy.stats import norm,binomtest,chi2_contingency
def read(n):return pd.read_csv('raw/'+n+'.csv')
d=read('orders')
s=read('stores').set_index('store_id')
a=read('experiment_assignment').set_index('customer_id').experiment_group
c=read('customers').set_index('customer_id')
assert a.index.is_unique and c.index.is_unique and set(a.index)==set(c.index)
k=json.load(open('raw/cost_sheet.json'))
z=d.created_at.str.endswith('Z')
t=pd.to_datetime(d.created_at.str.rstrip('Z'),format='mixed')
d['local']=t+pd.to_timedelta(z*330,unit='m')
print(len(d),z.sum(),((t.dt.hour<4)!=(d.local.dt.hour<4)).sum(),d.duplicated().sum())
canonical=d.store_id.map(s.city)
print((canonical!=d.city).sum(),(canonical!=d.customer_id.map(c.city)).sum(),(canonical!=d.rider_id.map(read('riders').set_index('rider_id').city)).sum())
print(pd.crosstab(d.city,canonical))
d.city=canonical
print(d.drop(columns=['source_system','created_at']).duplicated().sum())
db=sqlite3.connect(':memory:')
pd.DataFrame(dict(id=d.order_id,utc=z)).to_sql('raw',db,index=False)
d=d.drop_duplicates('order_id').query('not is_test')
r=d.query("status=='REFUNDED'").set_index('order_id')
r.index=r.index.str.removesuffix('-R')
d=d.query("status=='DELIVERED'").copy()
assert r.index.isin(d.order_id).all() and (r.gmv<0).all()
d['refund']=-d.order_id.map(r.gmv).fillna(0)
d['arm']=d.customer_id.map(a)
d['date']=d.local.dt.normalize()
d['week']=(d.date-pd.Timestamp('2026-09-28')).dt.days//7+1
d['hour']=d.local.dt.hour
d['band']=np.where(d.hour<4,'Night','Day')
d['ontime']=d.delivered_minutes<=d.promised_minutes
d['revenue']=k['gross_margin_on_goods']*(d.gmv-d.discount)+d.delivery_fee
d['rider']=d.hour.map(read('cost_rider_by_hour').set_index('hour').rider_cost_per_order)
d['pack']=k['packaging_cost_per_order']
print(d.week.value_counts(),d.isna().sum())
p=d[d.week>0].copy()
n=p[p.hour<4]
print(n.store_id.map(s.night_enabled).value_counts(),n.groupby('arm').delivery_fee.describe())
cost=k['night_store_cost_per_store_per_night_inr']
grid=pd.MultiIndex.from_product([s.index[s.night_enabled],pd.date_range('2026-09-28',periods=56)],names=['store_id','date'])
counts=n.groupby(['store_id','date']).size().reindex(grid,fill_value=0)
print('empty',sum(counts==0))
p['fixed']=0.
p.loc[n.index,'fixed']=cost/n.groupby(['store_id','date']).order_id.transform('size')
p['orders']=1
empty=counts[counts==0].reset_index(name='orders')
empty['city']=empty.store_id.map(s.city)
empty['week']=(empty.date-pd.Timestamp('2026-09-28')).dt.days//7+1
empty['band']='Night'
empty['fixed']=cost
cols='city week band arm customer_id store_id orders gmv refund discount delivery_fee revenue rider pack fixed ontime'.split()
f=pd.concat([p[cols],empty],ignore_index=True)
f['cm']=f.revenue.fillna(0)-f.rider.fillna(0)-f.pack.fillna(0)-f.fixed
assert np.isclose(f.fixed.sum(),cost*len(grid))
f.to_sql('post',db,index=False)
a.to_frame('arm').to_sql('assigned',db)
db.execute('create index by_user on post(customer_id,band)')
d[['order_id']].to_sql('delivered',db,index=False)
for i,q in enumerate(open('answers.sql').read().strip().split(';'),1):
 if q.strip():print(i,pd.read_sql(q,db).to_string(index=False))
metrics='gmv discount delivery_fee revenue rider pack fixed cm'.split()
for keys in [['band'],['city','band']]:
 g=f.groupby(keys)[['orders']+metrics].sum()
 print(g[['orders']].join(g[metrics].div(g.orders,axis=0)).round(2).to_string())
print(f.groupby('band').cm.sum())
export=f.copy()
export.customer_id=pd.factorize(f.customer_id)[0]
export[cols+['cm']].to_parquet('facts.parquet',index=False,compression='zstd')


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


