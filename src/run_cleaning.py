from pathlib import Path
import duckdb
from verify_phase1 import verify
out=Path('data/processed')
out.mkdir(parents=True,exist_ok=True)
with duckdb.connect(str(out/'zippto.duckdb')) as db:
    db.begin()
    db.execute(Path('sql/01_cleaning.sql').read_text())
    verify(db)
    db.commit()
    for table in ['cleaned_all_orders','cleaned_delivered_orders','cleaned_customers','cleaned_experiment','cleaned_stores','cleaned_riders','cost_rider_by_hour','refunds']:
        db.execute(f"COPY {table} TO '{out}/{table}.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)")
    db.execute(f"COPY dq_audit TO '{out}/dq_audit.csv' (HEADER)")
    Path('docs').mkdir(exist_ok=True)
    Path('docs/dq_audit.csv').write_bytes((out/'dq_audit.csv').read_bytes())
