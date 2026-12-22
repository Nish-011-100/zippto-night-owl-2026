from pathlib import Path
import json,duckdb
import pandas as pd
import numpy as np
from scipy import stats
out=Path('data/processed')
with duckdb.connect(str(out/'zippto.duckdb')) as db:
    db.execute(Path('sql/04_experiment.sql').read_text())
    u=db.sql('FROM experiment_users ORDER BY customer_id').df()
    fees=db.sql('FROM fee_compliance ORDER BY arm').df()
assert len(u)==u.customer_id.nunique()==42000 and fees.deviations.sum()==0
rng=np.random.default_rng(20260928)
result={'seed':20260928,'replicates':5000,'fees':fees.to_dict('records'),'srm':{},'balance':{}}
for city,g in [('All',u),*u.groupby('city')]:
    counts=g.arm.value_counts().sort_index()
    result['srm'][city]={**counts.to_dict(),'chi_square_p':stats.chisquare(counts).pvalue}
control,free=[g for _,g in u.groupby('arm',sort=True)]
for key in ['pre_orders','pre_gmv','tenure']:
    a,b=control[key].to_numpy(float),free[key].to_numpy(float)
    result['balance'][key]=dict(control=a.mean(),free=b.mean(),welch_p=stats.ttest_ind(b,a,equal_var=False).pvalue,
        rank_p=stats.mannwhitneyu(b,a,alternative='two-sided').pvalue)

def summarize(g):
    weeks=g[[f'w{i}' for i in range(1,9)]].to_numpy(float)
    n=weeks.sum(axis=1)
    values=np.column_stack([100*(n>0),n,g.basket,g.contribution,g.contribution,
        g.contribution+g.allocated,weeks,weeks[:,:2].mean(1),weeks[:,-2:].mean(1)])
    den=np.ones_like(values)
    den[:,[2,4]]=n[:,None]
    mean=values.sum(0)/den.sum(0)
    # Linearize ratios at user level for Welch tests. Ordinary means stay unchanged.
    scores=mean+(values-mean*den)/den.mean(0)
    # All inactive rows have zero numerators. Pool them into one multinomial cell.
    active=np.ascontiguousarray(values[n>0])
    probs=np.r_[np.ones(len(active)),len(n)-len(active)]/len(n)
    boot=[]
    for _ in range(50):
        counts=rng.multinomial(len(n),probs,size=100)[:,:-1]
        sums=counts.astype(float)@active
        draws=sums/len(n)
        draws[:,[2,4]]=sums[:,[2,4]]/sums[:,1,None]
        boot.append(draws)
    return mean,scores,np.vstack(boot)
a,x,ba=summarize(control)
b,y,bb=summarize(free)
p=stats.ttest_ind(y,x,equal_var=False,axis=0).pvalue
pooled=(x[:,0].sum()+y[:,0].sum())/100/len(u)
z=(b[0]-a[0])/100/np.sqrt(pooled*(1-pooled)*(1/len(x)+1/len(y)))
result['conversion_z_p']=2*stats.norm.sf(abs(z))
def ci(v):return np.percentile(v,[2.5,97.5]).tolist()
labels=['conversion_pct','orders_per_user','aov','cm_per_user','cm_per_order','before_fixed_per_user']+[f'week_{i}' for i in range(1,9)]+['early','late']
rows=[]
for i,name in enumerate(labels):
    rows.append(dict(metric=name,control=a[i],free=b[i],delta=b[i]-a[i],lift_pct=100*(b[i]/a[i]-1),
        welch_p=p[i],delta_ci=ci(bb[:,i]-ba[:,i]),lift_ci=ci(100*(bb[:,i]/ba[:,i]-1))))
result['effects']=rows[:6]
result['weekly']=rows[6:14]
result['periods']=rows[-2:]
relative=lambda v:100*(v[...,-1]-v[...,-2])
change=relative(bb/ba)
point=relative(b/a)
result['novelty']={'relative_change_pp':point,'relative_ci':ci(change),
    'relative_p':2*stats.norm.sf(abs(point/change.std(ddof=1))),
    'absolute_change':float(np.diff((b-a)[-2:])[0]),'absolute_ci':ci(np.diff((bb-ba)[:,-2:],axis=1)),
    'absolute_p':stats.ttest_ind(y[:,-1]-y[:,-2],x[:,-1]-x[:,-2],equal_var=False).pvalue}
# Sensitivity only. OLS with HC1 standard errors and pre-treatment variables.
design=np.column_stack([np.ones(len(u)),u.arm.eq('free_delivery'),u.tenure,u.pre_orders,u.pre_gmv,
                        pd.get_dummies(u.city,drop_first=True,dtype=float)]).astype(float)
outcome=u[[f'w{i}' for i in range(1,9)]].sum(axis=1).to_numpy(float)
beta=np.linalg.lstsq(design,outcome,rcond=None)[0]
residual=outcome-design@beta
weights=design@np.linalg.inv(design.T@design)[:,1]
se=np.sqrt(np.sum((weights*residual)**2)*len(u)/(len(u)-design.shape[1]))
result['adjusted']={'orders_per_user_delta':beta[1],'ci':(beta[1]+np.array([-1.96,1.96])*se).tolist(),
                    'p':2*stats.norm.sf(abs(beta[1]/se))}
print(result['adjusted'])
for folder in [out,Path('report')]:
    (folder/'experiment_results.json').write_text(json.dumps(result,allow_nan=False,indent=2))
    pd.DataFrame(result['weekly']).to_csv(folder/'experiment_weekly.csv',index=False)
print(result['novelty'])
