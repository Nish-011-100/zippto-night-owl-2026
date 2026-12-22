from pathlib import Path
import pandas as pd
base=Path('data/raw')
out=['# Zippto v1.1 | Input profile','Public version omits individual records. Full samples stay in data/processed/profile.md.']
private=[]
for file in sorted(base.glob('*')):
    if not file.is_file():continue
    out.extend(['','## '+file.name,'','```text'])
    if file.stem in ['orders','customers','experiment_assignment','riders']:
        d=pd.read_csv(file)
        private.extend([file.name,d.head().to_string(index=False)])
        out.extend([f'{len(d):,} rows',pd.DataFrame({'type':d.dtypes,'null':d.isna().sum(),'distinct':d.nunique()}).to_string()])
        for col in d:
            if d[col].nunique()<=25:out.append(d[col].value_counts(dropna=False).to_string())
        if file.stem=='orders':
            out.extend([f'Exact copies {d.duplicated().sum()}, repeated IDs {d.order_id.duplicated().sum()}',
                pd.crosstab(d.created_at.str.replace(r'\d','0',regex=True),d.source_system).to_string(),
                d.select_dtypes('number').lt(0).groupby(d.status).sum().to_string(),
                pd.crosstab(d.order_id.str.replace(r'\d+','#',regex=True),d.is_test).to_string(),
                pd.crosstab(d.promo_code.fillna('none'),d.is_test).to_string(),
                pd.crosstab(d.store_id,d.is_test).to_string()])
            r=d.query("status=='REFUNDED'")
            out.append(f"Refunds with -R matching a parent ID: {r.order_id.str.removesuffix('-R').isin(d.order_id).sum()} of {len(r)}")
    else:out.append(file.read_text(encoding='utf8'))
    out.append('```')
out.append('Use the explicit test flag. Customers have no email or test field. Store and promo patterns alone do not establish test status.')
Path('docs').mkdir(exist_ok=True)
Path('data/processed').mkdir(parents=True,exist_ok=True)
Path('docs/data_profile.md').write_text('\n'.join(out),encoding='utf8')
Path('data/processed/profile.md').write_text('\n'.join(out+private),encoding='utf8')
