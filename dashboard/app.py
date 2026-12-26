"""Zippto dashboard. Private DuckDB locally, aggregate-only mirror on static hosts."""
import json,os,sys,re
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Night Owl | Zippto',layout='wide')
browser=sys.platform=='emscripten'
base=Path('.') if browser else Path(__file__).resolve().parents[1]
dbfile=base/'data/processed/zippto.duckdb'
native=dbfile.exists() and not browser
assets=base if browser else base/('data/processed' if native else 'report')
teal='#00796D'
navy='#8474DC'
red='#CA5439'

@st.cache_data
def load(name):
    if native:
        import duckdb
        with duckdb.connect(str(dbfile),read_only=True) as db:
            return db.sql('from dashboard_'+name).df()
    return pd.read_csv((base if browser else base/'dashboard/data')/(name+'.csv'))

def interval(x):return f'{x[0]:+.3f} to {x[1]:+.3f}'
def chart(frame,x,y,color=teal,mark='bar',height=220):
    st.vega_lite_chart(frame,{'height':height,'mark':{'type':mark,'color':color,'tooltip':True},
        'encoding':{'x':{'field':x,'type':'ordinal','axis':{'labelAngle':0}},
        'y':{'field':y,'type':'quantitative','scale':{'zero':True}}}},use_container_width=True)

def totals(df,keys):
    t=df.groupby(keys,as_index=False)[['n','net','gross','cm','timely']].sum()
    t['AOV']=t.gross/t.n
    t['CM per order']=t.cm/t.n
    t['On time %']=100*t.timely/t.n
    return t.drop(columns=['gross','cm','timely']).rename(columns={'n':'Orders','net':'Net GMV'}).round(2)

# Static styles only. Leave Streamlit's native color scheme and keyboard focus intact.
st.html("""<style>
[data-testid="stMainBlockContainer"],.main .block-container {max-width:1460px;padding:3.8rem clamp(1rem,3vw,3.5rem) 4rem}
[data-testid="stSidebarUserContent"]{padding-top:0}
[data-testid="stSidebar"] h2{font-size:1.32rem;letter-spacing:-.03em}
[data-testid="stMetric"]{padding:.8rem 1rem;border:1px solid rgba(128,151,174,.27);
    background:rgba(122,144,175,.055);border-radius:12px}
[data-testid="stMetricValue"]{font-size:clamp(1.25rem,2vw,1.9rem);font-weight:650;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
[data-testid="stMetricLabel"] p{font-size:.84rem;font-weight:500}
[data-testid="stTabs"] [role="tablist"]{gap:1.4rem;overflow-x:auto}
[data-testid="stTabs"] [role="tab"] p{font-size:.96rem;font-weight:600}
[data-testid="stTabs"] [aria-selected="true"] p{color:#149e94}
[data-baseweb="tab-highlight"]{background:#149e94}
[data-testid="stMain"] h1{font-size:2rem;letter-spacing:-.04em;padding:.2rem 0 .3rem}
[data-testid="stMain"] h4{padding:.25rem 0;letter-spacing:-.02em}
[data-testid="stMain"] [data-testid="stVerticalBlock"]{gap:.8rem}
[data-testid="stDecoration"]{background:linear-gradient(90deg,#159c93 0 55%,#8B78E6 55% 100%)}
@media(max-width:760px){
 [data-testid="stTabs"] [role="tablist"]{gap:.85rem}
 [data-testid="stMetric"]{padding:.6rem .75rem}
 [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {gap:.5rem;flex-wrap:wrap}
 [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) >div {flex:1 1 145px;min-width:0}
}
</style>""")

# Chart events and keyboard controls drive the same aggregate detail view.
METRICS={'Contribution / order':'CM per order','Orders':'Orders','Net GMV':'Net GMV',
         'Average order value':'AOV','On-time rate':'On time %'}

def rupees(amount):
    return f"{'−' if amount<0 else ''}₹{abs(amount):,.2f}"

def apply_point(key,field,target,choices):
    selected=st.session_state.get(key,{}).get('selection',{}).get('focus',[])
    if selected:
        item=selected[0].get(field)
        value=f'Week {item}' if field=='Week' else item
        if value in choices:
            st.session_state[target]=value
            if selected[0].get('band') in ('Night','Day'):
                st.session_state['focus_band']=selected[0]['band']

def metric_text(value,metric):
    if metric=='Orders':
        return f'{value:,.0f}'
    if metric=='On time %':
        return f'{value:.2f}%'
    return rupees(value)

def plot_domain(values,shared):
    low,high=values.min(),values.max()
    if shared:
        low,high=min(0,low),max(0,high)
    padding=(high-low)*.16 if high>low else max(1,abs(low)*.03)
    return [float(low-padding),float(high+padding)]

def comparison(frame,field,metric,target,choices,shared):
    city=field=='City'
    for period,color in [('Night','#9983EC'),('Day','#19A79A')]:
        points=frame[frame.band==period].sort_values(field).copy()
        if points.empty:
            continue
        values=points[metric]
        domain=plot_domain(frame[metric] if shared else values,shared)
        low,high=[metric_text(n,metric) for n in (values.min(),values.max())]
        span=f'{low} to {high}' if low!=high else low
        st.markdown(f'**{period}**  ·  {span}')
        points['Label']=[metric_text(v,metric) for v in values]
        chart_key=f'explore_{field}_{period}'
        number={'field':metric,'type':'quantitative','scale':{'domain':domain,'nice':False,'zero':False},
                'axis':{'title':None,'tickCount':4,'format':'.3~s' if metric in ['Orders','Net GMV'] else ',.2~f',
                        'labelOverlap':True,'gridOpacity':.22}}
        category={'field':field,'type':'ordinal','axis':{'title':None,'labelAngle':0,'labelFontSize':12}}
        if not city:
            category['axis']['labelExpr']="'W' + datum.label"
        encoded={'y' if city else 'x':category,'x' if city else 'y':number,
            'tooltip':[{'field':field,'type':'ordinal'},{'field':'band','title':'Band'},
                *[{'field':s,'type':'quantitative','format':',.0f' if s=='Orders' else ',.2f'}
                  for s in ['Orders','CM per order','Net GMV','AOV','On time %']]]}
        if city:
            # Put exact amounts in the axis labels so they never overlap selectable dots.
            expr='datum.label'
            for name,label in zip(points.City,points.Label):
                expr=f'datum.label === {json.dumps(name)} ? {json.dumps(name+"   "+label)} : ({expr})'
            category['axis'].update(labelExpr=expr,labelLimit=168,grid=True,gridOpacity=.24)
        point={'type':'point','filled':True,'opacity':1,'size':120,'color':color,'cursor':'pointer'}
        mark=point if city or len(points)==1 else {'type':'line','strokeWidth':2.8,'color':color,
                                                  'point':{'filled':True,'size':95,'cursor':'pointer'}}
        spec={'height':148,'encoding':encoded,'mark':mark,
              'params':[{'name':'focus','select':{'type':'point','fields':[field,'band'],'toggle':False,'clear':False}}]}
        st.vega_lite_chart(points,spec,key=chart_key,use_container_width=True,
            on_select=lambda key=chart_key:apply_point(key,field,target,choices))

def clear_focus():
    for name,value in [('focus_city','All cities'),('focus_week','All weeks'),('focus_store','All stores'),('focus_band','Both bands')]:
        st.session_state[name]=value

@st.fragment
def explorer():
    city_options=['All cities']+sorted(view.city.unique())
    week_options=['All weeks']+[f'Week {i}' for i in sorted(view.wk.unique())]
    band_options=sorted(view.band.unique())
    if len(band_options)>1:
        band_options.insert(0,'Both bands')
    for name,options in [('focus_city',city_options),('focus_week',week_options),('focus_band',band_options)]:
        if st.session_state.get(name) not in options:
            st.session_state[name]=options[0]
    with st.container(border=True):
        title,picker=st.columns([1.5,1])
        title.markdown('#### Compare day and night' if view.band.nunique()>1 else '#### Compare cities and weeks')
        picker_label='Chart metric'
        metric=METRICS[picker.selectbox(picker_label,list(METRICS),label_visibility='collapsed')]
        shared=st.toggle('Use a shared scale for day and night',value=False)
        st.caption(('Each pair uses the same scale including zero.' if shared else 'Each chart zooms to its own range. Compare the numbers for absolute differences.')+' Select a city dot, then a week to explore stores.')
        a,b=st.columns(2)
        with a:
            st.markdown('**By city**')
            comparison(totals(view,['city','band']).rename(columns={'city':'City'}),'City',metric,'focus_city',city_options,shared)
        with b:
            area=st.session_state['focus_city']
            weekly=view if area=='All cities' else view[view.city==area]
            st.markdown(f'**By study week**  ·  {area}')
            comparison(totals(weekly,['wk','band']).rename(columns={'wk':'Week'}),'Week',metric,'focus_week',week_options,shared)
    with st.container(border=True):
        st.markdown('#### Store performance')
        a,b,c,store_col=st.columns(4)
        city=a.selectbox('Focus city',city_options,key='focus_city')
        week=b.selectbox('Focus week',week_options,key='focus_week')
        focus_band=c.selectbox('Time of day',band_options,key='focus_band')
        slice_=view
        stores=subset(load('stores'))
        if city!='All cities':
            slice_=slice_[slice_.city==city]
            stores=stores[stores.city==city]
        if week!='All weeks':
            wk=int(week.split()[1])
            slice_=slice_[slice_.wk==wk]
            stores=stores[stores.wk==wk]
        if focus_band!='Both bands':
            slice_=slice_[slice_.band==focus_band]
        stores=stores[stores.band.isin(slice_.band.unique())]
        ids=['All stores']+sorted(stores.store_id.unique())
        if st.session_state.get('focus_store') not in ids:
            st.session_state['focus_store']=ids[0]
        store=store_col.selectbox('Store',ids,key='focus_store')
        if store!='All stores':
            stores=stores[stores.store_id==store]
        if band=='Specific hours':
            st.caption('Store totals cover the full day or night bands containing your hours. City and weekly charts use the exact hours.')
        if stores.empty:
            st.info('No stores for this combination. Clear the focus or select a different week.')
        else:
            count=stores.n.sum()
            st.markdown(f'**{store}**  ·  {count:,} orders  ·  **{rupees(stores.cm.sum()/count)}** per order  ·  {rupees(stores.cm.sum())} contribution')
            keys=['store_id','band'] if store=='All stores' else ['wk','band']
            table=stores.groupby(keys,as_index=False)[['cm','n']].sum()
            table['CM / order (₹)']=table.cm/table.n
            table=table.rename(columns={'wk':'Week','band':'Band','store_id':'Store','n':'Orders','cm':'Total CM (₹)'})
            if store=='All stores':
                table=table.sort_values('CM / order (₹)')
            elif table.Week.nunique()>1:
                st.caption('Weekly contribution per order at the selected store, in INR. The scale switch above applies here too.')
                for period,series in table.groupby('Band'):
                    values=series['CM / order (₹)']
                    limits=plot_domain(table['CM / order (₹)'] if shared else values,shared)
                    st.markdown(f'**{period}**  ·  {rupees(values.min())} to {rupees(values.max())}')
                    st.vega_lite_chart(series,{'height':140,'mark':{'type':'line','point':True,'tooltip':True,
                        'color':'#19A79A' if period=='Day' else '#9983EC'},
                        'encoding':{'x':{'field':'Week','type':'ordinal','axis':{'labelAngle':0}},
                        'y':{'field':'CM / order (₹)','type':'quantitative','scale':{'domain':limits,'zero':False,'nice':False}}}},
                        use_container_width=True)
            st.dataframe(table.round(2),hide_index=True,use_container_width=True,height=min(318,38+35*len(table)))
            st.download_button('Export store results',table.round(2).to_csv(index=False),'night-owl-stores.csv','text/csv')
        st.button('Clear focus',on_click=clear_focus,key='clear_detail')
    with st.expander('Weekly totals and city ranking'):
        st.dataframe(totals(view,['wk']).rename(columns={'wk':'Week'}),hide_index=True,use_container_width=True)
        st.dataframe(totals(view,['city']).sort_values('Net GMV',ascending=False),hide_index=True,use_container_width=True)

d=load('metrics')
cities=sorted(d.city.unique())
with st.sidebar:
    st.header('Zippto  /  Filters')
    st.caption('03 AUG – 22 NOV 2026   ·   IST')
    market=st.multiselect('Cities',cities,placeholder='All cities') or cities
    period=st.radio('Period',['Post-launch','Pre-launch','All weeks'])
    lo,hi={'Post-launch':(9,16),'Pre-launch':(1,8),'All weeks':(1,16)}[period]
    lo,hi=st.slider('Study weeks',lo,hi,(lo,hi),key=period)
    band=st.selectbox('Hour band',['All hours','Night','Day','Specific hours'])
    hours={'All hours':list(range(24)),'Night':list(range(4)),'Day':list(range(4,24))}.get(band)
    if hours is None:hours=st.multiselect('IST hour starting at',list(range(24)),default=[0])
    group=st.selectbox('Experiment group',['All','Free delivery','Control'])
    arms=['free_delivery','control'] if group=='All' else [group.lower().replace(' ','_')]
    st.caption('Night covers 00:00–03:59 IST. Week 9 marks launch. The experiment and forecast use their full study populations.')
    st.markdown('[Read the report](https://nish-011-100.github.io/zippto-night-owl-2026/report/Zippto_Night_Owl_Report.pdf)')
def subset(df):
    return df[df.city.isin(market)&df.arm.isin(arms)&df.wk.between(lo,hi)]
selection=subset(d)
view=selection[selection.hr.isin(hours)]
st.title('Night Owl')
start=pd.Timestamp('2026-08-03')+pd.Timedelta(weeks=lo-1)
end=start+pd.Timedelta(days=7*(hi-lo+1)-1)
scope='All cities' if len(market)==len(cities) else ', '.join(market)
st.caption(f'{start:%d %b} – {end:%d %b %Y}   ·   {scope}   ·   {band}   ·   {group if group!="All" else "Both groups"}   ·   INR')
overview,unit,test,bonus,ask=st.tabs(['Overview','Unit economics','Experiment','Forecast & halo','Ask the data'])
with overview:
    if view.empty:st.info('No deliveries in this selection. Try a different hour or period.')
    else:
        v=view.sum(numeric_only=True)
        rep=load('repeat')
        mask=sum(1<<h for h in hours if h<4)
        r=rep[rep.city.isin(market)&rep.arm.isin(arms)&(rep.lo==max(9,lo))&(rep.hi==hi)&(rep['mask']==mask)]
        buyers=r.buyers.sum()
        summaries=[]
        for name,g in view.groupby('band',sort=False):
            margin=g.cm.sum()/g.n.sum()
            summaries.append(f"**{name}**  {rupees(margin)} per order  ({g.n.sum():,} deliveries)")
        st.markdown('   ·   '.join(summaries))
        vals=[('Delivered orders',f'{v.n:,.0f}'),('Net GMV (₹)',f'{v.net:,.2f}'),('Avg. order value (₹)',f'{v.gross/v.n:,.2f}'),
              ('Contribution / order (₹)',f'{v.cm/v.n:,.2f}'),('Night repeat',f'{100*r.repeaters.sum()/buyers:.2f}%' if buyers else '—'),
              ('On time',f'{100*v.timely/v.n:.2f}%')]
        for i in [0,3]:
            for col,(label,val) in zip(st.columns(3),vals[i:i+3]):col.metric(label,val)
        st.caption(f'{r.repeaters.sum():,.0f} of {buyers:,} night buyers ordered at least twice in this selection.' if buyers else 'Night repeat requires at least one night buyer.')
        explorer()
@st.fragment
def cost_panel():
    st.subheader('From basket to contribution')
    st.caption('INR per delivery. Goods revenue equals 22% of the discounted basket. Refunds reduce net GMV separately.')
    for col,(label,g) in zip(st.columns(2),view.groupby('band')):
        t=g.sum(numeric_only=True)
        moves=[t.gross,-t.discount,-.78*(t.gross-t.discount),t.fees,-t.rider,-t.pack,-t.fixed]
        running=0
        rows=[]
        for name,value in zip(['GMV','Discount','Goods cost','Fee','Rider','Pack','Store'],moves):
            rows.append([name,running,running+value/t.n,value/t.n])
            running+=value/t.n
        rows.append(['CM',0,running,running])
        with col:
            st.markdown(f'**{label}   ·   ₹{running:.2f} / order**')
            wf=pd.DataFrame(rows,columns=['Step','Start','End','Change']).round(2)
            st.vega_lite_chart(wf,{'height':235,'mark':{'type':'bar','tooltip':True},'encoding':{
              'x':{'field':'Step','type':'ordinal','sort':None,'axis':{'labelAngle':-35}},
              'y':{'field':'End','type':'quantitative','title':'INR'},'y2':{'field':'Start'},
              'color':{'condition':{'test':'datum.Change < 0','value':red},'value':teal}}},use_container_width=True)
    if not view.empty:st.dataframe(totals(view,['city','band']),hide_index=True,use_container_width=True)
    st.markdown('#### Hourly performance')
    st.caption('Full clock for selected cities, weeks and arms. Hours 04 and 05 have no orders. Hover a cell for city-level metrics.')
    curve=totals(selection,['hr']).set_index('hr').reindex(range(24)).rename_axis('Hour').reset_index()
    chart(curve,'Hour','CM per order',navy,'line')
    display=st.radio('City heatmap',['CM per order','Orders','AOV','On time %'],horizontal=True)
    heat=totals(selection,['city','hr']).rename(columns={'hr':'Hour','city':'City'})
    st.vega_lite_chart(heat,{'height':max(65,36*len(market)),
        'mark':{'type':'rect','cornerRadius':3,'tooltip':True},
        'encoding':{'x':{'field':'Hour','type':'ordinal','scale':{'domain':list(range(24)),'paddingInner':.08},
                         'axis':{'labelAngle':0,'labelOverlap':True,'title':'Hour (IST)'}},
                    'y':{'field':'City','type':'ordinal','title':None,'scale':{'paddingInner':.09}},
                    'color':{'field':display,'type':'quantitative','legend':{'orient':'bottom'},
                        'scale':({'domainMid':0,'range':['#CB5638','#F4EACD','#008778']}
                                 if display=='CM per order' and heat[display].min()<0 else {'scheme':'tealblues'})}}},
        use_container_width=True)
    location=st.selectbox('Drill into a city',['All selected']+list(market))
    stores=subset(load('stores'))
    stores=stores[stores.band.isin(view.band.unique())]
    cal=load('calendar')
    cal=cal[cal.city.isin(market)&cal.wk.between(lo,hi)]
    if location!='All selected':
        stores=stores[stores.city==location]
        cal=cal[cal.city==location]
    st.caption('Store comparisons use full selected bands. The staffing calendar covers all arms and all night hours.')
    table=stores.groupby(['city','store_id'],as_index=False)[['n','cm']].sum()
    table['CM per order']=table.cm/table.n
    st.dataframe(table.sort_values('CM per order').round(2),hide_index=True,use_container_width=True)
    with st.expander(f'{len(cal)} store-nights  ·  {(cal.night_orders==0).sum()} idle  |  Study total 896 / 0 idle'):
        st.dataframe(cal,hide_index=True,use_container_width=True)
with unit:
    cost_panel()
with test:
    e=json.loads((assets/'experiment_results.json').read_text())
    st.subheader('The early frequency lift faded')
    st.caption('Full randomized cohort  ·  20,902 control and 21,098 free  ·  5,000 user bootstrap samples')
    st.write('50:50 allocation p = 0.339. Free users were 2.95 days newer on average (p = 0.00885). Adjustment moved the orders per user difference from +0.0966 to +0.0968.')
    for col,i,label in zip(st.columns(3),[0,1,3],['Conversion (pp)','Orders / user','CM / user (₹)']):
        m=e['effects'][i]
        col.metric(label,f"{m['delta']:+.4f}")
        col.caption(f"Free {m['free']:.4f} · Control {m['control']:.4f}  \n95% CI {interval(m['delta_ci'])}")
    st.markdown('**31.90% in weeks 1–2 → 3.67% in weeks 7–8**   ·   Change −28.23 pp, p < 0.001')
    w=pd.DataFrame(e['weekly'])
    w['Launch week']=range(1,9)
    w['Lift %']=w.lift_pct.round(2)
    w['Low']=w.lift_ci.str[0]
    w['High']=w.lift_ci.str[1]
    st.vega_lite_chart(w,{'height':235,'encoding':{
        'x':{'field':'Launch week','type':'ordinal','axis':{'labelAngle':0}},
        'tooltip':[{'field':k,'type':'quantitative','format':'.2f' if k!='Launch week' else 'd'}
                   for k in ['Launch week','Lift %','Low','High']]},
        'layer':[{'mark':{'type':'area','color':'#8B78E6','opacity':.23},
                  'encoding':{'y':{'field':'Low','type':'quantitative','title':'Lift (%)'},'y2':{'field':'High'}}},
                 {'mark':{'type':'rule','strokeDash':[5,4],'color':'#8997AC'},'encoding':{'y':{'datum':0}}},
                 {'mark':{'type':'line','point':True,'color':'#8B78E6','strokeWidth':3},
                  'encoding':{'y':{'field':'Lift %','type':'quantitative'}}}]},use_container_width=True)
    st.caption('Shading shows the weekly 95% confidence interval. The dashed line marks zero lift.')
    st.dataframe(pd.DataFrame([dict(metric=m['metric'],control=m['control'],free=m['free'],change=m['delta'],CI=interval(m['delta_ci']),p=f"{m['welch_p']:.3g}") for m in e['effects']]),hide_index=True,use_container_width=True)
    st.caption('The conversion z test gives p = 0.377. AOV and per-order margins are conditional on ordering. Before fixed excludes shared store charges.')
@st.fragment
def bonus_panel():
    h=json.loads((assets/'bonus_halo.json').read_text())
    st.subheader('Did the waiver lift daytime orders?')
    for title,m in [('Day orders / assignment',h['itt']['daytime']),('Day net GMV / assignment',h['itt']['net']),('Adopter difference in differences',h['observational']['change'])]:
        st.write(f"**{title}**  {m['delta']:+.3f}  ·  95% CI {interval(m['ci'])}  ·  p = {m['p']:.3f}")
    st.caption('Only assignment is randomized. Adopters selected themselves and both order intervals include zero.')
    st.subheader('Four-week demand outlook')
    loc=st.selectbox('Forecast market',['Overall']+cities)
    fc=pd.read_csv(assets/'bonus_forecast.csv')
    fc=fc[fc.city==loc].copy()
    past=pd.read_csv(assets/'night_history.csv').rename(columns={'dt':'date',loc:'actual'})
    graph=pd.concat([past[['date','actual']],fc],ignore_index=True)
    st.metric('Projected orders · 23 Nov – 20 Dec',f'{fc.forecast.sum():,.0f}')
    layers=[]
    for key,shade in [('95','#D3E9EB'),('80','#84C9BD')]:
        layers.append({'mark':{'type':'area','color':shade},'encoding':{'y':{'field':'low'+key,'type':'quantitative','title':'Night orders','scale':{'zero':False}},'y2':{'field':'high'+key}}})
    for key,color in [('actual',navy),('forecast',teal)]:
        layers.append({'mark':{'type':'line','color':color,'tooltip':True},'encoding':{'y':{'field':key,'type':'quantitative'}}})
    st.vega_lite_chart(graph,{'height':260,'encoding':{'x':{'field':'date','type':'temporal'}},'layer':layers},use_container_width=True)
    st.caption('Navy = actual, teal = forecast. Inner band 80%, outer 95% daily prediction intervals. Same offer and coverage assumed. Final 14 days held out for testing.')
    scores=pd.read_csv(assets/'backtest.csv')
    st.dataframe(scores[scores.city==loc].round(2),hide_index=True,use_container_width=True)
    st.download_button('Download daily forecast',fc.to_csv(index=False),'forecast.csv')


with bonus:
    bonus_panel()

# Only approved identifiers can enter the SELECT statement.
dims={'city':'city','week':'wk','hour':'hr','band':'band','group':'arm'}
formulas={'orders':'sum(n)','margin':'sum(cm)/sum(n)','net gmv':'sum(net)','aov':'sum(gross)/sum(n)','on time':'100*sum(timely)/sum(n)','refund rate':'100*sum(gross-net)/sum(gross)'}
def sql_for(key):
    dim,metric,scope,order=key
    col=dims[dim]
    clause="" if scope=='All' else f" WHERE band = '{scope}'"
    return f"SELECT {col}, {formulas[metric]} AS result FROM selected{clause} GROUP BY {col} ORDER BY result {order}, {col}"
def interpret(question):
    q=question.lower().replace('-',' ')
    if re.search(r'\b(drop|delete|insert|update|alter|create|copy|attach|install|load|call|pragma|export|truncate|merge)\b|;|--|/\*',q):
        raise ValueError('Only read-only metric questions are supported.')
    metric=next((v for k,v in [('refund','refund rate'),('margin','margin'),('contribution','margin'),('cm','margin'),('net gmv','net gmv'),('gmv','net gmv'),('on time','on time'),('aov','aov'),('average order value','aov'),('order','orders')] if k in q),None)
    dim=next((v for k,v in [('city','city'),('cities','city'),('week','week'),('hour','hour'),('group','group'),('arm','group'),('band','band')] if k in q),'city')
    both='night' in q and 'day' in q
    if both:dim='band'
    scope='All' if both else 'Night' if 'night' in q else 'Day' if 'day' in q else 'All'
    order='ASC' if any(w in q for w in ['lowest','worst','least','fewest']) else 'DESC'
    key=os.getenv('OPENAI_API_KEY') if not browser else None
    if not browser and not key:
        try:key=st.secrets.get('OPENAI_API_KEY')
        except (FileNotFoundError,KeyError):pass
    if key:
        try:
            import urllib.request
            # Constrained translation. Only the question and public schema are sent.
            payload={'model':os.getenv('OPENAI_MODEL','gpt-4o-mini'),'messages':[
                {'role':'system','content':f'Return only JSON with dim from {list(dims)}, metric from {list(formulas)}, scope from All/Night/Day, order ASC or DESC. Use city if unspecified. Select identifiers for a read-only aggregate SQL template.'},
                {'role':'user','content':question[:600]}],'response_format':{'type':'json_object'}}
            request=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(payload).encode(),
                headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            with urllib.request.urlopen(request,timeout=12) as response:
                obj=json.loads(json.load(response)['choices'][0]['message']['content'])
            if obj['dim'] in dims and obj['metric'] in formulas and obj['scope'] in ['Day','Night','All'] and obj['order'] in ['ASC','DESC']:
                return tuple(obj[k] for k in ['dim','metric','scope','order'])
        except Exception:st.caption('Model unavailable. Using local templates.')
    if not metric:raise ValueError('Ask about orders, net GMV, AOV, margin, on-time percentage or refund rate.')
    return dim,metric,scope,order

def answer(key):
    dim,metric,scope,order=key
    sql=sql_for(key)
    selected=view.copy()
    if not browser:
        import duckdb
        with duckdb.connect(str(dbfile),read_only=True,config={'enable_external_access':'false'}) if native else duckdb.connect(':memory:',config={'enable_external_access':'false'}) as con:
            con.register('selected',selected)
            return sql,con.sql(sql).df()
    # Browser runtime uses the identical aggregate formulas without a database download.
    if scope!='All':selected=selected[selected.band==scope]
    col=dims[dim]
    s=selected.groupby(col)[['n','net','gross','cm','timely']].sum()
    s['result']={'orders':s.n,'margin':s.cm/s.n,'net gmv':s.net,'aov':s.gross/s.n,
        'on time':100*s.timely/s.n,'refund rate':100*(s.gross-s.net)/s.gross}[metric]
    return sql,s[['result']].reset_index().sort_values(['result',col],ascending=[order=='ASC',True])

@st.fragment
def chat_panel():
    st.subheader('Ask the data')
    st.caption('Sidebar filters apply. Use the sidebar for specific cities, weeks and experiment arms. SQL uses the filtered aggregate view named selected.')
    if browser:st.caption('Browser mode uses local aggregate templates and shows the equivalent DuckDB SQL.')
    else:st.caption('When an API key is configured, the question and metric names go to OpenAI. Customer data stays local.')
    prompts=['Which city has the lowest night margin?','Compare day and night AOV','Rank net GMV by city','Show on-time % by week']
    for col,prompt in zip(st.columns(4),prompts):
        if col.button(prompt):st.session_state['question']=prompt
    with st.form('ask'):
        question=st.text_input('Your question',key='question',max_chars=600)
        submitted=st.form_submit_button('Run analysis')
    if question:
        try:
            key=interpret(question)
            query,result=answer(key)
            st.code(query,language='sql')
            if result.empty:st.info('No matching deliveries. Broaden the filters.')
            else:
                result=result.rename(columns={'result':key[1]})
                st.dataframe(result.round(2),hide_index=True,use_container_width=True)
                chart(result,dims[key[0]],key[1])
        except ValueError as err:st.warning(str(err))



with ask:
    chat_panel()
