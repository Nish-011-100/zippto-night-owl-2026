import streamlit as st
import pandas as pd
st.set_page_config(page_title='Zippto | Night Owl',layout='wide')
@st.cache_data
def load():
 return pd.read_csv('summary.csv')
d=load().rename(columns={'Time':'On time %','CM':'CM/order','Repeat':'Repeat %'})
filters={}
metrics=['Orders','GMV','AOV','CM/order','Repeat %','On time %']
st.caption('ZIPPTO   /   OPERATIONS     •     28 SEP – 22 NOV 2026     /     IST')
st.title('Night Owl')
with st.expander('Launch findings   /   All cities, eight weeks', expanded=True):
 st.markdown('**Night contribution was −₹21.52 per delivery.** The fee waiver increased orders per user by 14.85% but cut night contribution by ₹12.48 per assigned user before store costs.')
 st.caption('Experiment-wide estimates include non-buyers. Filters below apply to delivered-order metrics only.')
 st.markdown('[CFO memo and analysis](Night-Owl.pdf)  ·  [SQL answers](https://github.com/Nish-011-100/zippto-night-owl-2026/blob/main/answers.md)')
for col,key,label in zip(st.columns(4),['city','band','week','arm'],['City','Hour band','Week','Experiment']):
 val=col.selectbox(label,['All']+sorted(set(d[key])-{'All'}))
 filters[key]=val
def split(key):
 mask=pd.Series(True,index=d.index)
 for k,v in dict(filters,store_id='All').items():
  if k==key:mask &= d[k]!='All' if v=='All' else d[k]==v
  elif key=='store_id' and k=='city' and v=='All':continue
  else:mask &= d[k]==v
 return d[mask].set_index(key)[metrics]
def summary(d):
 return split('scope2').iloc[0]
d=d.assign(scope2='total')
for col,(label,v) in zip(st.columns(6),summary(d).items()):
 col.metric(label,f'{v:,.0f}' if label in ['GMV','Orders'] else f'{v:,.2f}')
st.caption('INR  •  Night is 00:00–03:59. Repeat counts buyers with 2+ orders within the selection. Store cost stays allocated at the original store-night rate.')
metric=st.selectbox('Compare a metric',metrics,index=3)
left,right=st.columns(2)
with left:
 st.markdown('**Launch week**')
 st.bar_chart(split('week')[[metric]],color='#07867F')
with right:
 st.markdown('**City**')
 st.bar_chart(split('city')[[metric]],color='#325280')
with st.expander('Compare day and night or experiment groups'):
 st.dataframe(split('band').round(2),use_container_width=True)
 st.dataframe(split('arm').round(2),use_container_width=True)
 st.caption('Set the corresponding filter to All to see both rows. Buyer-level repeat is conditional on purchasing.')
st.subheader('Store drill-down')
st.dataframe(split('store_id').sort_values('CM/order').round(2),use_container_width=True)
st.caption('Select a city above to narrow stores. Weekly repeat resets each week.')
st.subheader('Ask the data')
q=st.chat_input('Try “Which store has the lowest margin?”')
if q:
 q=q.lower()
 key=next((v for w,v in [('store','store_id'),('week','week'),('group','arm'),('band','band'),('city','city')] if w in q),'city')
 m=next((v for w,v in [('margin','CM/order'),('cm','CM/order'),('repeat','Repeat %'),('time','On time %'),('gmv','GMV'),('aov','AOV'),('order','Orders')] if w in q),None)
 if m:
  st.write(q)
  st.dataframe(split(key)[[m]].sort_values(m,ascending=any(w in q for w in ['low','worst','least','fewest'])).round(2))
 else:st.info('Ask for orders, GMV, AOV, margin, repeat or on-time by city, store, group, band or week. Filters apply.')


