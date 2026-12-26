from streamlit.testing.v1 import AppTest
t=AppTest.from_file('dashboard/app.py',default_timeout=45).run()
def check():
    if t.exception:raise RuntimeError([x.message for x in t.exception])
    print([m.value for m in t.metric[:6]])
check()
assert [m.value for m in t.metric[:6]]==['173,726','95,121,024.41','558.37','77.13','85.72%','68.90%']
for prompt in ['Which city has the lowest night margin?','Compare day and night AOV','Rank net GMV by city','Show on-time % by week']:
    next(b for b in t.button if b.label==prompt).click().run()
    check()
    assert t.code and t.code[0].value.startswith('SELECT')
t.text_input[0].input('DROP TABLE post').run()
assert t.warning and not t.code
t.text_input[0].input('').run()
t.sidebar.selectbox[0].select('Night').run()
check()
assert [m.value for m in t.metric[:6]]==['29,343','13,561,155.98','475.08','-21.52','85.72%','80.31%']
t.sidebar.selectbox[0].select('Day').run()
check()
assert [m.value for m in t.metric[:6]]==['144,383','81,559,868.43','575.30','97.17','—','66.58%']
t.sidebar.selectbox[0].select('Specific hours').run()
t.sidebar.multiselect[1].set_value([4,5]).run()
check()
t.sidebar.selectbox[0].select('All hours').run()
t.sidebar.radio[0].set_value('All weeks').run()
check()
assert t.metric[0].value=='316,981'
t.sidebar.multiselect[0].set_value(['Mumbai','Hyderabad']).run()
t.sidebar.selectbox[1].select('Control').run()
check()

