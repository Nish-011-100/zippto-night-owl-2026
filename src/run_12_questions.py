import duckdb,json
from pathlib import Path
out=Path('data/processed')
sql=Path('sql/03_12_questions.sql').read_text().strip()
questions=['Delivered orders, all weeks','Net GMV ranked by city','Night share (%)','AOV','On time (%)','Contribution per order','Lowest night contribution per order','Night buyers with 2+ night orders (%)','Refunds / GMV (%)','Repeated rows','UTC rows','Night orders per assignment and lift (%)']
lines=['# Delivered orders | INR | Launch onward unless noted','','Q6 and Q7 use the costed delivery ledger from sql/02_unit_economics.sql, including any idle store costs.','','| # | Question | Answer | Exact DuckDB SQL |','|---|---|---|---|']
data={}
with duckdb.connect(str(out/'zippto.duckdb'),read_only=True) as db:
    assert len(sql.splitlines())==len(questions)==12
    for i,(label,q) in enumerate(zip(questions,sql.splitlines()),1):
        frame=db.sql(q).df()
        frame.to_csv(out/f'q{i}.csv',index=False)
        data[f'Q{i}']=frame.to_dict('records')
        if i==12:
            answer=', '.join(f'{a} {r:.6f}' for a,r,l in frame.values)+f", lift +{frame.lift.max():.2f}%"
        elif i in [1,10,11]:
            answer=f'{frame.iat[0,0]:,.0f}'+(' (3,579 sales and cancellations + 123 refunds)' if i==10 else '')
        elif frame.shape[1]==1:answer=f'{frame.iat[0,0]:.2f}%'
        else:answer='<br>'.join(f'{key} {v:,.2f}' for key,v in frame.values)
        print(i,label,answer)
        lines.append(f'| {i} | {label} | {answer} | `{q}` |')
for p in [out,Path('report')]:
    (p/'q1_to_q12.json').write_text(json.dumps(data,indent=2,allow_nan=False))
Path('answers.sql').write_text(sql+'\n')
for path in ['report/answer_table.md','answers.md']:
    Path(path).write_text('\n'.join(lines)+'\n')
