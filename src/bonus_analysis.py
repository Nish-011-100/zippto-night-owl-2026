"""Eight-week daytime outcomes and daily seasonal regression forecasts."""
from pathlib import Path
import json, duckdb
import numpy as np
import pandas as pd
from scipy.stats import t,ttest_ind
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path('data/processed')
db=duckdb.connect(str(root/'zippto.duckdb'),read_only=True)
u=db.sql("""SELECT e.customer_id,e.experiment_group arm,
 countif(o.is_post_launch AND o.is_night)>0 adopter,
 countif(NOT o.is_post_launch AND NOT o.is_night) pre,
 countif(o.is_post_launch AND NOT o.is_night) daytime,
 sum(if(o.is_post_launch AND NOT o.is_night,o.net_gmv,0)) net
 FROM cleaned_experiment e LEFT JOIN cleaned_delivered_orders o USING(customer_id)
 GROUP BY ALL ORDER BY 1""").df()
u=u.fillna({'daytime':0,'pre':0,'adopter':False})
assert len(u)==42000 and u.daytime.sum()==144383 and u.pre.sum()==143255
rng=np.random.default_rng(20260928)
u['change']=u.daytime-u.pre
def contrast(group,columns):
    estimates=[]
    for _,g in u.groupby(group,sort=True):
        x=g[columns].to_numpy(float)
        # Sample whole users with replacement, keeping paired outcomes together.
        draws=np.vstack([x[rng.integers(len(x),size=(25,len(x)))].mean(axis=1) for _ in range(200)])
        estimates.append((x,draws))
    (a,ad),(b,bd)=estimates
    return {key:dict(base=a[:,i].mean(),comparison=b[:,i].mean(),delta=b[:,i].mean()-a[:,i].mean(),
        p=ttest_ind(b[:,i],a[:,i],equal_var=False).pvalue,ci=np.percentile(bd[:,i]-ad[:,i],[2.5,97.5]).tolist())
        for i,key in enumerate(columns)}
halo=dict(itt=contrast('arm',['daytime','net']),observational=contrast('adopter',['pre','daytime','change']),
          adopters=int(u.adopter.sum()),non_adopters=int((~u.adopter).sum()),replicates=5000,seed=20260928)
print(halo)
daily=db.sql("""SELECT order_date_ist AS dt,city,sum(orders) n FROM post WHERE band='Night'
 GROUP BY ALL ORDER BY 1,2""").df().pivot(index='dt',columns='city',values='n').fillna(0)
assert len(daily)==56 and daily.sum().sum()==29343
daily['Overall']=daily.sum(axis=1)
# Linear time trend plus six weekday contrasts. Predict a new observation, including residual noise.
def predict(y,horizon):
    days=np.arange(len(y)+horizon)
    design=np.column_stack([np.ones(len(days)),days,np.eye(7)[days%7,1:]])
    x,z=design[:len(y)],design[len(y):]
    beta=np.linalg.lstsq(x,y,rcond=None)[0]
    df=len(y)-x.shape[1]
    sigma=np.sqrt(np.sum((y-x@beta)**2)/df)
    se=sigma*np.sqrt(1+np.sum((z@np.linalg.inv(x.T@x))*z,axis=1))
    pred=z@beta
    out={'forecast':pred}
    for level in [80,95]:
        half=t.ppf(.5+level/200,df)*se
        out['low'+str(level)]=np.maximum(0,pred-half)
        out['high'+str(level)]=pred+half
    return pd.DataFrame(out)
frames=[]
scores=[]
for city in daily:
    y=daily[city].to_numpy(float)
    actual=y[-14:]
    for method,hat in [('Seasonal trend',predict(y[:-14],14).forecast.to_numpy()),('Repeat last week',np.tile(y[-21:-14],2))]:
        scores.append(dict(city=city,model=method,MAE=np.mean(abs(actual-hat)),MAPE=100*np.mean(abs(actual-hat)/actual)))
    future=predict(y,28)
    future['date']=pd.date_range(daily.index.max()+pd.Timedelta(days=1),periods=28)
    future['city']=city
    frames.append(future)
fc=pd.concat(frames,ignore_index=True)
assert np.allclose(fc[fc.city=='Overall'].forecast,fc[fc.city!='Overall'].groupby('date').forecast.sum())
scores=pd.DataFrame(scores)
print(scores,fc.groupby('city').forecast.sum())
for folder in [root,Path('report')]:
    (folder/'bonus_halo.json').write_text(json.dumps(halo,indent=2,allow_nan=False))
    fc.to_csv(folder/'bonus_forecast.csv',index=False,float_format='%.6f')
    scores.to_csv(folder/'backtest.csv',index=False,float_format='%.4f')
    daily.to_csv(folder/'night_history.csv')
charts=Path('report/charts')
charts.mkdir(exist_ok=True)
fig,ax=plt.subplots(figsize=(10,3.7),layout='constrained')
f=fc[fc.city=='Overall']
ax.plot(daily.index,daily.Overall,color='#173653',label='Observed',lw=2)
for level,color in [(95,'#d5eee9'),(80,'#8cd2c5')]:
    ax.fill_between(f.date,f['low'+str(level)],f['high'+str(level)],color=color,label=f'{level}% prediction interval')
ax.plot(f.date,f.forecast,color='#00665c',lw=2,label='Projected')
ax.axvline(f.date.min(),ls=':',color='#57758a')
ax.set_ylabel('Delivered night orders')
ax.spines[['top','right','left']].set_visible(False)
ax.grid(axis='y',alpha=.2)
ax.legend(loc='upper center',ncol=4,frameon=False,bbox_to_anchor=(.5,1.16))
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d %b'))
fig.savefig(charts/'night_demand_forecast.png',dpi=240)


