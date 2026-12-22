# Zippto Night Owl

[Open the live Streamlit dashboard](https://nish-011-100.github.io/zippto-night-owl-2026/) · [Read the CFO memo and analysis](Night-Owl.pdf) · [Review all 12 answers and SQL](answers.md)

End the general waiver. Night contribution was INR -21.52 per delivery. The randomized offer increased orders per assigned user by 14.85% but cut contribution even before shared staffing charges.

## Phase 2–4 review

[Reconciliation tables](docs/dq_audit_walkthrough.md) · [All answers with SQL](report/answer_table.md) · [Experiment readout](report/experiment_readout.md)

[Day and night](report/unit_econ_by_hour_band.csv) · [City by band](report/unit_econ_by_city_hour_band.csv) · [24 hours](report/unit_econ_by_hour_24.csv) · [Store-night calendar checks](report/store_nights.csv)

The review adds bootstrap intervals and a weeks 7–8 versus 1–2 test alongside the original PDF's analytical intervals and half-period comparison. The new tenure sensitivity check confirms that the point estimate is stable.

## Audit trail

[Input profile](docs/data_profile.md) · [Cleaning SQL](sql/01_cleaning.sql) · [Row counts](docs/dq_audit.csv) · [AI judgment](docs/ai_audit_log.md) · [Experiment estimates](effects.csv)

The first five audit rows flag overlapping issues and retain every observation. The next rows form a sequential count reconciliation. Refunds are linked to parent orders before filtering to deliveries. The original sales and cancellations remain available in cleaned_all_orders.

## Reproduce

Use Python 3.11. Extract the supplied Zippto Night Owl v1.1 archive into data/raw/ with orders.csv directly inside. Run from the repository root.

```sh
pip install -r requirements.txt
python src/profile_data.py
python src/run_cleaning.py
python src/verify_phase1.py
python build.py
python cube.py
python src/check_results.py
python src/sensitivity.py
python report.py
streamlit run app.py
```

The dashboard alone needs only app.py, summary.csv, Streamlit and pandas. GitHub Pages uses the [stlite browser runtime](https://github.com/whitphx/stlite) to run the same Python app. Allow time for the first download. Select Night to reproduce questions 4–6 and 8. Select city, week and group to drill into stores. The chat ranks the six metrics by store, city, band, week or group using keywords and current filters.

- src/run_cleaning.py verifies the DuckDB transaction before commit. Full samples, the database and Parquet files remain under ignored data/processed/. build.py reads those verified tables, runs the SQL stages in sql/02 through sql/04, mirrors the question SQL to answers.sql in data/processed/zippto.duckdb, writes local facts.parquet and exports effects.csv. The source archive and customer-level outputs stay local.
- cube.py computes each selection independently so repeat buyers are counted once across weeks. The smallest published cell covers 55 orders.
- report.py renders the fixed v1.1 narrative and query labels alongside calculated tables. Revisit narrative and validation constants if changing data versions.
- The primary contrast counts every assigned user. Margin follows the supplied cost sheet. See pages 3–5 for fixed cost allocation, inference, sensitivity and the four-week forecast.



