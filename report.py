from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as pd
pdf=Canvas('Night-Owl.pdf',pagesize=(612,792))
pdf.setTitle('Zippto | Night Owl decision review')
ink='#122940'; teal='#00766C'; rust='#AC402E'
def line(x,y,t,size=11,color=ink,font='Helvetica'):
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
 line(535,24,f'0{i}   /   06',9)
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
page(1,'End the blanket waiver. Keep a paid pilot.','CFO MEMO')
para('Keep paid nights in Bengaluru and Mumbai for four weeks. Test fewer open stores in Hyderabad and Gurugram only where shifts can actually be saved. Hold expansion until each market covers its avoidable costs.',13)
head('01    Night delivery lost INR 631,513 in eight weeks')
para('Each night order generated INR 48.71 before store costs. Keeping 16 stores open cost INR 70.23 per order. Bengaluru missed break-even by INR 1.77 per order, while Hyderabad missed by INR 52.14. A uniform shutdown risks losing positive contribution where staffing is committed.')
head('02    Free delivery bought frequency at a loss')
para('The waiver lifted night orders per assigned user by 14.85% (95% interval 10.09% to 19.83%). Even holding store spending constant, it reduced night contribution by INR 12.48 per assigned user. The conversion gain was only 0.35 percentage points and remains uncertain.')
head('03    Repeat use did not translate into lasting lift')
para('7,687 of 8,968 night buyers ordered again. Yet by week eight the two arms both averaged 0.084 night orders per user. Day orders showed no clear benefit. A high repeat rate among buyers alone cannot establish habit formation.')
head('Decision gate and risks')
para('Randomize comparable store zones to current or reduced hours and track total contribution, lost day sales and on-time delivery. Retain coverage where incremental contribution covers staffing. At the current mix that takes 48 orders per open store-night versus 33 observed.')
para('The experiment tested price, not whether nights should exist. Paid demand could fall, orders could move across stores and later retention is unknown. Review again after four weeks with a post-waiver holdout.')
page(2,'From 340,249 rows to 316,981 deliveries','DATA AUDIT')
grid([['Step','Affected','Remaining'],['Normalize UTC and store city','Overlapping fixes','340,249'],['Remove repeated IDs','3,702','336,547'],['Exclude tests (870 delivered, 30 cancelled)','900','335,647'],['Exclude genuine cancellations','8,661','326,986'],['Move negative refund rows to parent orders','10,005','316,981'],['Restrict to launch onward','143,255 pre','173,726']],[305,128,90])
head('Normalize before choosing a copy')
para('102,224 raw timestamps ending in Z receive +05:30. Keep local app times unchanged. Reading all clocks as local would switch the day/night label on 17,710 raw rows. 10,423 raw dates change and 201 rows cross launch. Weeks start Monday. Night includes 00:00 and excludes 04:00.')
para('Store ID resolves 102,359 raw spelling variants including BLR, Bangalore, Bombay, Gurgaon, Hyd and lowercase names. All rider cities agree. The 917 raw customer-city mismatches coincide in count with raw test flags. The 1,133 byte-equivalent field copies alone miss 2,569 duplicates. All 3,702 agree once city and time are standardized and source fields removed.')
head('Preserve the original sale')
para('Deduplicating 123 refund copies prevents INR 40,235.69 excess refunds. Strip -R from IDs. All 10,005 unique negative rows match deliveries. Attach the positive refund amount to the original order for net GMV and refund rates. Keep gross baskets for AOV. No missing delivery times or arms. The 259,991 blank promo labels remain blank because numeric discounts are present.')
head('AI review log')
para('AI drafted the joins, SQL and statistical tests. Its first experiment pass replaced customer keys with dashboard codes too early and returned zero buyers. SQL still counted 29,343 nights. Exporting a separate copy fixed the join. Assertions now reconcile both day and night totals, and the Streamlit night filter reproduced SQL margin and repeat.')
page(3,'Fixed costs erase the night surplus','UNIT ECONOMICS')
para('Per delivered order, INR. Revenue = 22% of (GMV minus discount) plus delivery fee. Contribution = revenue minus hourly rider cost, packaging and allocated store cost. Refunds reduce net GMV separately, following the supplied revenue formula.')
f=pd.read_parquet('data/processed/facts.parquet')
rows=[['City / band','Orders','GMV','Disc.','Fee','Rev.','Rider','Pack','Store','CM']]
for k,g in list(f.groupby('band'))+list(f.groupby(['city','band'])):
 label=k if isinstance(k,str) else k[0]+' / '+k[1][0]
 rows.append([label,f'{len(g):,}']+[f'{g[v].mean():.2f}' for v in 'gmv discount delivery_fee revenue rider pack fixed cm'.split()])
grid(rows,[100,54,48,44,43,48,45,39,47,52])
head('Density explains the city gap')
para('D = day, N = night. Each city operated four enabled stores for 56 nights. Allocate INR 2,300 within each store-date before filtering. The full calendar contains 896 store-nights, zero empty and INR 2,060,800 in charges. Empty dates would retain a cost-only entry.')
for city,g in f[f.band=='Night'].groupby('city'):
 v=len(g)/224
 line(40,y,city,10);pdf.setFillColor(teal);pdf.rect(148,y-1,v*7,10,stroke=0,fill=1)
 line(475,y,f'{v:.1f} orders',10);y-=22
y-=6
para('At unchanged basket and cost mix, INR 2,300 / 48.71 = 47.2 orders to break even. Restoring the fee alone may still leave stores below threshold. Day volume earned INR 14.03 million in contribution over the same period.')

e=pd.read_csv('effects.csv')
def table(data):
 rows=[['Outcome','Control','Free','Change','95% CI for change','p']]
 for _,r in data.iterrows():
  rows.append([r.metric]+[f'{v:.4f}' for v in [r.control,r.free,r.delta]]+[f'{r.low:.4f} to {r.high:.4f}','<.001' if r.p<.001 else f'{r.p:.3f}'])
 grid(rows,[105,74,74,74,143,58])
page(4,'More orders, little change in conversion','RANDOMIZED FEE TEST')
para('Include all 42,000 assigned customers, including zero orders. Control 20,902 vs free 21,098 passes a two-sided 50:50 binomial check (p=.341). City mix chi-square p=.492. Baseline counts below cover eight pre-launch weeks. Every control night charged INR 25, every treated night zero.')
table(e.iloc[:10])
head('How to read the effects')
para('Free minus control over eight weeks. Outcomes are night only except pre, day and total. Conversion is at least one night purchase, with change in percentage points. Before fixed is night contribution per assigned user excluding store charges. Total includes both bands with store allocations.')
para('Primary outcome: 15,754 / 21,098 versus 13,589 / 20,902 orders per assignment. Relative lift uses the log ratio with a 95% interval. Two-sided normal tests use independent user totals and delta-method errors for ratios, preserving repeat purchases within users. A second check shuffled user labels 9,999 times at fixed arm sizes (p=.0001). Secondary tests are exploratory and unadjusted.')
head('Why the cost basis matters')
para('Buyers and baskets are selected after assignment. Their averages describe the mix. More orders also absorb more shared overhead. Allocated CM intervals treat realized rates as fixed and ignore store spillovers. The before-fixed result isolates the price decision at unchanged staffing and remains clearly negative.')
page(5,'The early advantage fades','PERSISTENCE   /   OUTLOOK')
para('Night orders per assigned user by launch week. The last row compares each user’s average weekly orders in weeks 5-8 versus 1-4, then differences that change across arms.')
table(e.iloc[10:])
head('A smaller late effect is consistent with novelty')
para('The weekly gap shrank by 0.0119 orders per user (p<.001). Week eight alone cannot rule out small effects. Seasonality and a changing response to the offer could also explain the decline. Continued use after removing the waiver remains untested.')
head('Daytime demand is almost identical')
para('Night buyers averaged 3.439 day orders versus 3.437 for everyone else. Their baseline volumes were 3.454 versus 3.399. These self-selected groups cannot identify causality. Random assignment gives +0.033 day orders per user, with a 95% interval of -0.026 to +0.091.')
head('Four-week outlook under the current offer')
para('For Nov 23, Nov 30, Dec 7 and Dec 14, plan for 3,570 orders per week (14,280 total), the recent four-week average. A single week has an illustrative 95% prediction interval of 3,404 to 3,736 assuming independent normal weekly totals and stable demand. Four observations make this fragile.',10)
para('In rolling one-week tests for weeks 5-8, mean absolute error was 55 orders using last week, 78 using two weeks and 89 using four. Carrying week eight forward gives 14,152 orders. Keep the smoother baseline for staffing because four short tests cannot validate a month ahead. Refit after any price change.',10)
page(6,'Twelve answers with executable SQL','ANSWER TABLE   /   DUCKDB')
answers=['Clean deliveries  |  316,981','Net GMV  |  1 Bengaluru 32,123,771.74     2 Mumbai 29,164,027.49     3 Gurugram 17,017,372.66     4 Hyderabad 16,815,852.52','Night share  |  16.89%','AOV  |  Night 475.08    Day 575.30','On time  |  Night 80.31%    Day 66.58%','CM per order  |  Night -21.52    Day 97.17','Lowest night CM  |  Hyderabad -52.14','Night repeat  |  85.72%','Refunds / GMV  |  Night 2.72%    Day 1.81%','Duplicates removed  |  3,702','UTC raw rows  |  102,224','Orders per assignment  |  Free 0.746706    Control 0.650129    Lift +14.85%']
sql=open('answers.sql').read().splitlines()
with open('answers.md','w') as out:
 print('| # | Answer (INR) | DuckDB query |\n|---|---|---|',file=out)
 for i,(ans,q) in enumerate(zip(answers,sql),1):
  print('|',i,'|',ans.replace('|','-'),'| `'+q+'` |',file=out)
  for l in simpleSplit(str(i).zfill(2)+'   '+ans,'Helvetica-Bold',9,530):
   line(40,y,l,9,teal,'Helvetica-Bold');y-=13
  for l in simpleSplit(q,'Courier',8,530):
   line(40,y,l,8,ink,'Courier');y-=11
  y-=11
para('DuckDB holds dq_metrics (raw counts), cleaned_delivered_orders (all weeks), post (launch and idle costs) and assigned. Orders is a 1/0 count and ontime means delivered minutes <= promised minutes.',9)
assert y>24,y
pdf.save()


