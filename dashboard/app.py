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
navy='#294A72'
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

d=load('metrics')
cities=sorted(d.city.unique())
with st.sidebar:
    st.title('Zippto  /  Night Owl')
    st.caption('03 AUG – 22 NOV 2026  ·  IST')
    market=st.multiselect('Cities',cities,placeholder='All cities') or cities
    period=st.radio('Period',['Post-launch','Pre-launch','All weeks'])
    lo,hi={'Post-launch':(9,16),'Pre-launch':(1,8),'All weeks':(1,16)}[period]
    lo,hi=st.slider('Study weeks',lo,hi,(lo,hi),key=period)
    band=st.selectbox('Hour band',['All hours','Night','Day','Specific hours'])
    hours={'All hours':list(range(24)),'Night':list(range(4)),'Day':list(range(4,24))}.get(band)
    if hours is None:hours=st.multiselect('IST hour starting at',list(range(24)),default=[0])
    group=st.selectbox('Experiment group',['All','Free delivery','Control'])
    arms=['free_delivery','control'] if group=='All' else [group.lower().replace(' ','_')]
    st.caption('Launch is week 9. Night runs from midnight through 03:59. The randomized test and forecasts retain their original study populations.')
    st.markdown('[Read the report](https://nish-011-100.github.io/zippto-night-owl-2026/report/Zippto_Night_Owl_Report.pdf)')
def subset(df):
    return df[df.city.isin(market)&df.arm.isin(arms)&df.wk.between(lo,hi)]
selection=subset(d)
view=selection[selection.hr.isin(hours)]
st.caption('DELIVERY ECONOMICS    /    INR    •    WEEKS '+str(lo)+'–'+str(hi))
st.title('Night Owl')
overview,unit,test,bonus,ask=st.tabs(['Overview','Unit economics','Experiment','Bonus','Ask the data'])
with overview:
    if view.empty:st.info('No deliveries in this selection. Try a different hour or period.')
    else:
        v=view.sum(numeric_only=True)
        rep=load('repeat')
        mask=sum(1<<h for h in hours if h<4)
        r=rep[rep.city.isin(market)&rep.arm.isin(arms)&(rep.lo==max(9,lo))&(rep.hi==hi)&(rep['mask']==mask)]
        buyers=r.buyers.sum()
        vals=[('Delivered orders',f'{v.n:,.0f}'),('Net GMV',f'{v.net:,.2f}'),('AOV',f'{v.gross/v.n:,.2f}'),
              ('CM / order',f'{v.cm/v.n:,.2f}'),('Night repeat',f'{100*r.repeaters.sum()/buyers:.2f}%' if buyers else '—'),
              ('On time',f'{100*v.timely/v.n:.2f}%')]
        for i in [0,3]:
            for col,(label,val) in zip(st.columns(3),vals[i:i+3]):col.metric(label,val)
        st.caption('Repeat counts buyers with two or more night deliveries in the selected window. A dash means there were no eligible buyers.')
        a,b=st.columns(2)
        trend=totals(view,['wk']).rename(columns={'wk':'Week'})
        with a:chart(trend,'Week','Orders')
        with b:chart(trend,'Week','CM per order',navy,'line' if len(trend)>1 else 'bar')
        st.dataframe(totals(view,['city']).sort_values('Net GMV',ascending=False),hide_index=True,use_container_width=True)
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
    st.markdown('**24-hour contribution curve**')
    st.caption('Full clock for selected cities, weeks and arms. Hours 04 and 05 have no orders.')
    curve=totals(selection,['hr']).set_index('hr').reindex(range(24)).rename_axis('Hour').reset_index()
    chart(curve,'Hour','CM per order',navy,'line')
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
    chart(w,'Launch week','Lift %')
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
