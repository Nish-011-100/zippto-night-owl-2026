from pathlib import Path
import json,re,subprocess,sys,time,urllib.request,socket
import pandas as pd
import duckdb,pymupdf
root=Path('data/processed')
db=duckdb.connect(str(root/'zippto.duckdb'),read_only=True)
for name in ['metrics','calendar','stores','repeat']:
    a=db.sql('from dashboard_'+name).df()
    b=pd.read_csv('dashboard/data/'+name+'.csv')
    if name=='calendar':
        a.order_date_ist=a.order_date_ist.dt.strftime('%Y-%m-%d')
        assert len(a)==896 and a.night_orders.min()>0
    pd.testing.assert_frame_equal(a,b,check_dtype=False,atol=1e-6)
for name in ['bonus_halo.json','experiment_results.json','bonus_forecast.csv','night_history.csv','backtest.csv']:
    assert (root/name).read_bytes()==(Path('report')/name).read_bytes()
f=pd.read_csv('report/bonus_forecast.csv')
assert f.groupby('city').size().eq(28).all() and len(f)==140
assert not f.isnull().any().any()
assert (f[['low95','low80','forecast','high80','high95']].diff(axis=1).iloc[:,1:]>=0).all().all()
h=json.loads(Path('report/bonus_halo.json').read_text())
assert h['adopters']+h['non_adopters']==42000
assert abs(h['itt']['daytime']['delta']-0.032629885)<1e-7
report=pymupdf.open('report/Zippto_Night_Owl_Report.pdf')
memo=pymupdf.open('report/CFO_Memo.pdf')
assert len(report)==9 and len(memo)==1 and report[0].get_text()==memo[0].get_text()
assert 'CFO MEMO' in report[0].get_text()
assert all(len(page.get_text())>450 for page in report)
assert Path('Night-Owl.pdf').read_bytes()==Path('report/Zippto_Night_Owl_Report.pdf').read_bytes()
for md in [Path('README.md'),*Path('docs').glob('*.md'),*Path('report').glob('*.md')]:
    for link in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
        if not link.startswith(('https://','#')): assert (md.parent/link).is_file(),link
print('Mirrors, forecast, halo, internal links and nine pages including one-page memo verified.')
with socket.socket() as sock:
    sock.bind(('127.0.0.1',0))
    port=sock.getsockname()[1]
with (root/'streamlit.log').open('w') as log:
    server=subprocess.Popen([sys.executable,'-m','streamlit','run','dashboard/app.py','--server.address=127.0.0.1','--server.headless=true',f'--server.port={port}','--browser.gatherUsageStats=false'],stdout=log,stderr=log)
    try:
        for _ in range(30):
            try:
                with urllib.request.urlopen(f'http://127.0.0.1:{port}/_stcore/health',timeout=2) as r:
                    assert r.read()==b'ok'
                print('Streamlit HTTP health passed')
                break
            except OSError:time.sleep(.5)
        else:raise RuntimeError('Streamlit launch failed')
    finally:
        server.terminate()
        server.wait(timeout=10)
