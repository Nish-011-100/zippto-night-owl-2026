"""Run against the private build or an isolated copy containing only dashboard/ and report/."""
from streamlit.testing.v1 import AppTest

app=AppTest.from_file('dashboard/app.py',default_timeout=40).run()
def choose(label,value):
    widget=next((w for w in app.selectbox if w.label==label),None)
    assert widget is not None,label
    widget.select(value).run()
    assert not app.exception,[e.message for e in app.exception]

def summary():
    return ' '.join(m.value for m in app.markdown)

assert '₹21.52' in summary() and '₹97.17' in summary()
choose('Focus city','Hyderabad')
choose('Time of day','Night')
assert '5,061 orders' in summary() and '₹52.14' in summary()
next(b for b in app.button if b.label=='Clear focus').click().run()
assert '173,726 orders' in summary()
choose('Hour band','Night')
choose('Experiment group','Control')
choose('Focus city','Hyderabad')
choose('Focus week','Week 9')
choose('Store','SHYD00')
assert '81 orders' in summary() and '₹43.55' in summary()
choose('Chart metric','On-time rate')
assert '81 orders' in summary()
assert app.metric[0].value=='13,589'
app.sidebar.radio[0].set_value('Pre-launch').run()
assert not app.exception and app.info
choose('Hour band','Day')
assert '81 orders' not in summary()
print('City, week, store, arm, band, metric and empty-state checks passed.')
