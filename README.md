# Zippto Night Owl

**[Live Streamlit dashboard](https://nish-011-100.github.io/zippto-night-owl-2026/) · [Public report PDF](https://nish-011-100.github.io/zippto-night-owl-2026/report/Zippto_Night_Owl_Report.pdf) · [12-question answer table](report/answer_table.md) · [Reproducibility steps](#reproduce)**

[One-page CFO memo](report/CFO_Memo.pdf) · [AI judgment](report/ai_judgment.md) · [Experiment readout](report/experiment_readout.md) · [Daily forecast](report/bonus_forecast.csv)

End the blanket waiver. Keep selective paid service and test a tiered fee. Nights lost INR 21.52 per delivery. The waiver raised night orders per assignment by 14.85% but lowered contribution even at constant staffing. The randomized comparison cannot establish the effect of closing night service.

## Explore

Choose a metric on Overview, then click a city dot and a week on the trend chart. Each chart initially uses its own data range to show small changes. Turn on the shared scale to compare day and night levels directly. Store performance follows your city, week and band selection. Use the dropdowns for keyboard access. Pick a store to see its weekly contribution, export the filtered rows or clear the focus. The sidebar controls all six headline cards.

In Unit economics, switch the city heatmap between margin, orders, basket size and on-time delivery. Experiment shows weekly lift with a 95% confidence band.

Launch was week 9. Select Night to see 29,343 orders and 85.72% repeat. Choose All weeks to reconcile 316,981 deliveries. Store comparisons use the selected bands, calendar rows show whole shifts and the 24-hour curve keeps the full clock. The experiment and bonus analysis retain their study populations to avoid post-treatment selection.

The public link runs Streamlit in the browser via stlite on GitHub Pages. First launch downloads Python. The public version reads aggregate snapshots exported from DuckDB and uses matching local calculations for chat, displaying equivalent SQL. No individual records or keys are deployed.

## Reproduce

Use Python 3.11 from the repository root. For a dashboard-only run, install requirements and run streamlit run dashboard/app.py. On Streamlit Community Cloud select dashboard/app.py and Python 3.11. Without the private database the server uses the committed aggregate extracts and in-memory DuckDB.

For the full pipeline extract Zippto v1.1 to data/raw/ with orders.csv directly inside. No raw files belong in Git.

```sh
python -m pip install -r requirements.txt
python src/profile_data.py
python src/run_cleaning.py
python src/verify_phase1.py
python build.py
python src/check_results.py
python src/sensitivity.py
python src/bonus_analysis.py
python src/dashboard_data.py
python report.py
python src/test_dashboard.py
python src/test_explorer.py
python src/final_checks.py
streamlit run dashboard/app.py
```

The private launch reads data/processed/zippto.duckdb and the Phase 4–5 exports. The dashboard generator materializes the same aggregate tables in DuckDB and dashboard/data/. It computes repeat counts across every contiguous post-launch week range and every nonempty combination of night hours. Each buyer belongs to one city and assignment arm. The older summary.csv and cube.py are retained for regression comparison only.

### Ask the data

Choose a sample or ask about orders, net GMV, AOV, contribution margin per order, on-time percentage or refund rate by city, week, band, group or hour. Set specific cohorts in the sidebar. No key is needed. For optional server-side model translation set OPENAI_API_KEY in Streamlit secrets or the environment and optionally OPENAI_MODEL. Only the question and approved metric identifiers are sent. Avoid sensitive question text. The model selects from fixed identifiers. Only the application constructs a single aggregate SELECT on the selected view. External file access is disabled. A failed request falls back to templates.

### Evidence

- [Profiling](docs/data_profile.md) · [Duplicate and timezone reconciliation](docs/dq_audit_walkthrough.md) · [Quality checks](docs/dq_audit.csv) · [AI log](docs/ai_audit_log.md)
- [Cleaning](sql/01_cleaning.sql) · [Costs](sql/02_unit_economics.sql) · [Questions](sql/03_12_questions.sql) · [Assignment analysis](sql/04_experiment.sql)
- [Store nights](report/store_nights.csv) · [City economics](report/unit_econ_by_city_hour_band.csv) · [Hourly economics](report/unit_econ_by_hour_24.csv)
- [Daytime halo](report/bonus_halo.json) · [Forecast backtest](report/backtest.csv) · [Forecast chart](report/charts/night_demand_forecast.png)

The fixed report narrative and validation constants apply to v1.1. The forecast assumes unchanged fees and coverage. The seasonal model had 4.61% holdout MAPE versus 3.91% for repeating the preceding week.
