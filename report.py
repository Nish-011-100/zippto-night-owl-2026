from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
pdf=Canvas('Night-Owl.pdf',pagesize=(612,792))
pdf.setTitle('Zippto | Night Owl decision review')
ink='#122940'; teal='#00766C'; rust='#AC402E'
def line(x,y,t,size=11,color=ink,font='Helvetica'):
 if isinstance(t,str):t=t.replace('–','-')
 pdf.setFillColor(color);pdf.setFont(font,size)
 assert pdf.stringWidth(t,font,size)+x<600,(t,x)
 pdf.drawString(x,y,t)
def page(i,title,tag):
 global y
 if i>1:
  assert y>24,y
  pdf.showPage()
 line(40,748,'ZIPPTO    /    NIGHT OWL                                    '+tag,10,teal,'Helvetica-Bold')
 line(40,697,title,24,ink,'Helvetica-Bold')
 line(40,24,'FINANCE    /    28 SEP - 22 NOV 2026     +     INR     /     IST',9,teal)
 line(535,24,f'0{i}   /   09',9)
 y=660
def head(t):
 global y
 line(40,y,t,14,teal,'Helvetica-Bold');y-=22
def para(t,size=11):
 global y
 for l in simpleSplit(t,'Helvetica',size,525):
  line(40,y,l,size);y-=size+5
 y-=13
def grid(rows,widths,h=23):
 global y
 for j,row in enumerate(rows):
  pdf.setFillColor(ink if not j else ('#EAF4F3' if j%2 else '#F4F7FA'))
  pdf.rect(40,y-6,532,h,fill=1,stroke=0)
  x=46
  for t,w in zip(row,widths):
   line(x,y,str(t),9,'white' if not j else rust if str(t).startswith('-') else ink)
   x+=w
  y-=h
 y-=12

# Run from the repository root using python report.py.
from pathlib import Path
import json,shutil,duckdb
import pandas as pd
out=Path('report')
db=duckdb.connect('data/processed/zippto.duckdb',read_only=True)
ex=json.loads(Path('data/processed/experiment_results.json').read_text())
def document(file,num,tag):
    paragraphs=(out/file).read_text(encoding='utf8').strip().split('\n\n')
    page(num,paragraphs[0][2:],tag)
    for j,p in enumerate(paragraphs[1:]):
        if p.startswith('## '):head(p[3:])
        else:para(p,12 if j==0 else 11)

document('cfo_memo.md',1,'CFO MEMO')
page(2,'From 340,249 rows to 316,981 deliveries','DATA QUALITY')
head('Distinct event IDs separate refunds from copies')
rows=[['Event','Raw','Unique IDs','Duplicates']]
for status,n,u in db.sql('select status,count(*),count(distinct order_id) from raw_orders group by 1 order by 2 desc').fetchall():
    rows.append([status,f'{n:,}',f'{u:,}',f'{n-u:,}'])
rows.append(['Total','340,249','336,547','3,702'])
grid(rows,[150,120,120,120])
para('Only 1,133 copies match all raw fields. Store city and IST normalization reveal 2,569 additional copies. Q10 includes 3,579 non-refund copies and 123 refund copies. Refund IDs retain their -R suffix through deduplication.')
head('Clock formats across all raw events')
grid([['Source','Format','Rows','Action'],['app','YYYY-MM-DD HH:MM:SS','238,025','Retain IST'],['legacy_pos','YYYY-MM-DDTHH:MM:SSZ','102,224','Add 05:30'],['Other / missing','Including explicit offsets','0','Fail validation']],[115,185,90,125])
para('10,423 dates change, 201 records cross launch and 17,710 change band. These counts overlap. Night is 00:00 to before 04:00 IST. Weeks start Monday. Launch was 28 September 2026.')
head('The audit trail')
grid([['Rule','Affected','Remaining'],['Standardize city using the store dimension','102,359','340,249'],['Deduplicate normalized events','3,702','336,547'],['Exclude explicit test flags','900','335,647'],['Attach refunds to original sales','10,005','325,642'],['Remove cancelled orders','8,661','316,981'],['Set aside eight baseline weeks','143,255','173,726']],[320,100,100],20)
para('All 10,005 refunds match delivered parents, none cancelled. Refunds total INR 3,374,553.45. Blank promo names remain blank because numeric discounts are present.',10)
page(3,'Store costs turn a surplus into a loss','UNIT ECONOMICS')
para('Revenue = 22% of (GMV minus discount) plus delivery fee. Refunds reduce net GMV separately. Contribution subtracts rider, packaging and fixed store charges. All figures below are INR per delivery except order counts.')
rows=[['Market','Orders','GMV','Disc.','Fee','Rev.','Rider','Pack','Store','CM']]
for tbl in ['hour_band','city_hour_band']:
    for v in db.sql('from unit_econ_by_'+tbl).df().to_dict('records'):
        rows.append([v.get('city','All')+' / '+v['band'][0],f"{v['orders']:,}"]+[f'{v[k]:.2f}' for k in 'aov discount_per_order fee_per_order revenue_per_order rider_per_order pack_per_order store_per_order cm_per_order'.split()])
grid(rows,[100,54,48,44,43,48,45,39,47,52])
head('Night contribution waterfall   /   INR per order')
g=db.sql("from unit_econ_by_hour_band where band='Night'").df().iloc[0]
level=0
for i,(label,delta) in enumerate(zip(['Revenue','Rider','Packaging','Before store','Store','Final CM'],[g.revenue_per_order,-g.rider_per_order,-g.pack_per_order,0,-g.store_per_order,0])):
    start,end=(0,level) if i in [3,5] else (level,level+delta)
    x=49+i*88
    pdf.setFillColor(teal if end>=start else rust)
    pdf.rect(x,y-108+min(start,end)*.77,64,abs(end-start)*.77,stroke=0,fill=1)
    line(x,y-102+max(start,end)*.77,f'{end-start:+.2f}',10)
    line(x,y-147,label,9)
    level=end
y-=178
para('D = day, N = night. All 16 enabled stores incurred INR 2,300 for 56 nights. The 896 store-nights cost INR 2,060,800. Zero were idle. Allocate each shift to its own orders before filtering and retain any idle charges separately.',10)
para('At the current mix, INR 2,300 / 48.71 requires 48 orders per store-night to break even. The network averaged 32.75. Hyderabad averaged 22.59 versus 44.96 in Bengaluru.',10)
page(4,'Twelve questions with executable SQL','ANSWER TABLE   /   DUCKDB')
for row in Path('report/answer_table.md').read_text().splitlines():
    if not row.startswith('| ') or not row[2].isdigit():continue
    i,label,ans,q=[v.strip() for v in row.strip('|').split('|')]
    for ln in simpleSplit(i+'   '+label+'   /   '+ans.replace('<br>','    '),'Helvetica-Bold',9,530):
        line(40,y,ln,9,teal,'Helvetica-Bold');y-=12
    for ln in simpleSplit(q.strip('`'),'Courier',8,530):
        line(40,y,ln,8,ink,'Courier');y-=10
    y-=8
para('Q6 and Q7 use post, the costed delivery ledger including any idle charges. Q10 and Q11 read the raw audit. Q12 retains every assigned user, including non-buyers.',10)
page(5,'Free delivery raised order frequency','EXPERIMENT   /   INTEGRITY')
para('20,902 control and 21,098 treatment users. The 50:50 allocation test gives p = .339 overall and p = .237 to .963 across cities. All 13,589 control nights charged INR 25. All 15,754 treatment nights charged zero.')
head('Eight-week baseline and tenure at launch')
grid([['Metric','Control','Free','Welch p','Rank test p']]+[[k,*[f'{a:.4f}' for a in v.values()]] for k,v in ex['balance'].items()],[145,98,98,85,95])
para('Free users were 2.95 days newer (p = .00885). Adjusting for prior orders, GMV, tenure and city gives +0.0968 orders per user (HC1 robust CI 0.0672 to 0.1264). The raw estimate is +0.0966.')
head('Free minus control   /   eight weeks')
def pval(v):return '<.001' if v<.001 else f'{v:.3f}'
def interval(pair):return ' to '.join(f'{v:+.3f}' for v in pair)
rows=[['Night outcome','Control','Free','Change','95% CI','p']]
for i,m in enumerate(ex['effects']):
    rows.append([['Conversion %','Orders / user','AOV','CM / user','CM / order','Before fixed / user'][i]]+[f'{m[k]:.4f}' for k in ['control','free','delta']]+[interval(m['delta_ci']),pval(ex['conversion_z_p'] if i==0 else m['welch_p'])])
grid(rows,[112,75,70,68,150,50])
para('Frequency rose 14.85% (95% CI 10.12% to 19.87%). Conversion change is in percentage points. Conditional AOV and order margins can change with buyer mix. Before fixed is contribution excluding shared store charges.')
para('Intervals resample users 5,000 times within arms, keeping weeks together. Two-sided Welch tests use user totals or linearized ratios. Conversion uses a pooled two-proportion z test. Secondary comparisons are exploratory. Store allocations are held fixed.',10)
page(6,'The frequency advantage faded','EXPERIMENT   /   NOVELTY')
para('The relative lift fell from 31.90% in weeks 1–2 to 3.67% in weeks 7–8. The drop was 28.23 percentage points (95% CI 20.58 to 35.95, p < .001).',13)
head('Night orders per assigned user   /   relative lift and 95% CI')
for i,m in enumerate(ex['weekly']):
    x=75+i*65
    base=y-146
    lo,hi=m['lift_ci']
    pdf.setFillColor(teal)
    pdf.rect(x,base,35,m['lift_pct']*2.8,stroke=0,fill=1)
    pdf.setStrokeColor(ink)
    pdf.line(x+17,base+lo*2.8,x+17,base+hi*2.8)
    for val in [lo,hi]:pdf.line(x+11,base+val*2.8,x+23,base+val*2.8)
    line(x-2,base+hi*2.8+6,f"{m['lift_pct']:.1f}%",9)
    line(x+6,base-36,'W'+str(i+1),9)
pdf.line(45,base,563,base)
y-=218
grid([['Week','Control','Free','Lift %','95% lift CI (%)','p']]+[[i+1,f"{m['control']:.4f}",f"{m['free']:.4f}",f"{m['lift_pct']:.2f}",interval(m['lift_ci']),pval(m['welch_p'])] for i,m in enumerate(ex['weekly'])],[60,80,80,65,180,50])
para('The relative contrast uses a normal test with bootstrap standard error. The absolute weekly gap also narrowed by 0.0222 orders per user (95% CI 0.0164 to 0.0278, p < .001), comparing within-user changes. Weekly p-values test absolute gaps.')
para('The offer was still active. Fading lift is consistent with novelty, but the experiment cannot measure behavior after withdrawal or the effect of opening at night.',10)
page(7,'Little evidence of a daytime payoff','BONUS   /   HALO')
halo=json.loads(Path('data/processed/bonus_halo.json').read_text())
head('Randomized comparison   /   daytime deliveries')
rows=[['Measure','Control','Free','Change','95% CI','p']]
for label,v in zip(['Orders / user','Net GMV / user'],halo['itt'].values()):
    rows.append([label]+[f'{v[k]:.4f}' for k in ['base','comparison','delta']]+[interval(v['ci']),pval(v['p'])])
grid(rows,[100,80,80,68,150,50])
para('All 42,000 assignments are included. Over eight weeks the free arm had 0.0326 more daytime orders and INR 27.25 more daytime net GMV per user. Both intervals include zero. The data allow modest spillovers in either direction.')
head('Observed day orders   /   before and after launch')
obs=halo['observational']
grid([['Group','Users','Pre','Post','Change'],['Night adopters','8,968','3.4539','3.4391','-0.0148'],['Non-adopters','33,032','3.3991','3.4373','+0.0382']],[160,100,90,90,80])
para('The adopter change minus the non-adopter change was -0.0530 orders per user (95% CI -0.1138 to +0.0055, p = .089). The nearly identical post-launch averages obscure a small difference at baseline.')
head('Why the signs differ')
para('The experiment compares randomized prices. The second comparison groups people by a choice made after assignment. Night buyers can differ in schedules, prior demand or exposure to the offer. Parallel trends are unverified. The negative estimate cannot establish cannibalization.')
para('Both analyses use Welch tests and 5,000 within-group user bootstrap samples. Pre and post counts stay paired. Users without orders contribute zero. A future holdout after fee reinstatement would directly test retention.',10)
page(8,'Four weeks of night demand','BONUS   /   FORECAST')
para('23 November to 20 December 2026   /   13,433 projected deliveries if the current offer and footprint continue. The model cannot price in the proposed policy change.',12)
pdf.drawImage('report/charts/night_demand_forecast.png',40,y-197,width=532,height=197)
y-=226
score=pd.read_csv('report/backtest.csv')
fc=pd.read_csv('report/bonus_forecast.csv')
rows=[['Market','28-day orders','MAE','MAPE','Naive MAE','Naive MAPE']]
for city,g in score.groupby('city'):
    a,b=g.iloc[0],g.iloc[1]
    rows.append([city,f"{fc[fc.city==city].forecast.sum():,.0f}",f'{a.MAE:.2f}',f'{a.MAPE:.2f}%',f'{b.MAE:.2f}',f'{b.MAPE:.2f}%'])
grid(rows,[102,104,64,75,88,85])
para('Fit linear trend and weekday effects on 42 days. Forecast the last 14 days without updating. MAE is average absolute error in orders per day. MAPE is mean absolute percentage error. Repeating the previous week beat the model overall.',10)
para('Refit using all 56 days. The shaded intervals predict single days using Student t errors, including residual and parameter uncertainty. Independence, stable variance and continued trend are assumptions. City point forecasts sum before rounding. Intervals are not additive.',10)
para('For staffing, compare the seasonal projection with repeating the final week four times (14,152 orders). Refit as soon as fee or coverage changes take effect.',10)
document('ai_judgment.md',9,'AI JUDGMENT')
assert y>24,y
pdf.save()
shutil.copyfile('Night-Owl.pdf',out/'Zippto_Night_Owl_Report.pdf')
import pymupdf
with pymupdf.open('Night-Owl.pdf') as reader:
    assert len(reader)==9
    with pymupdf.open() as writer:
        writer.insert_pdf(reader,from_page=0,to_page=0)
        writer.save(out/'CFO_Memo.pdf')
