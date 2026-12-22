# Zippto Night Owl

[Open the live Streamlit dashboard](https://nish-011-100.github.io/zippto-night-owl-2026/) · [Read the CFO memo and analysis](Night-Owl.pdf) · [Review all 12 answers and SQL](answers.md)

End the general waiver. Night contribution was INR -21.52 per delivery. The randomized offer increased orders per assigned user by 14.85% but cut contribution even before shared staffing charges.

## Reproduce

Use Python 3.11. Extract the supplied Zippto Night Owl v1.1 archive into raw/ with orders.csv directly inside. Run from the repository root.

```sh
pip install -r requirements.txt
python build.py
python cube.py
python report.py
streamlit run app.py
```

The dashboard alone needs only app.py, summary.csv, Streamlit and pandas. GitHub Pages uses the [stlite browser runtime](https://github.com/whitphx/stlite) to run the same Python app. Allow time for the first download. Select Night to reproduce questions 4–6 and 8. Select city, week and group to drill into stores. The chat ranks the six metrics by store, city, band, week or group using keywords and current filters.

- build.py cleans, runs answers.sql in SQLite, writes local facts.parquet and exports effects.csv. The source archive and customer-level outputs stay local.
- cube.py computes each selection independently so repeat buyers are counted once across weeks. The smallest published cell covers 55 orders.
- report.py renders the fixed v1.1 narrative and query labels alongside calculated tables. Revisit narrative and validation constants if changing data versions.
- The primary contrast counts every assigned user. Margin follows the supplied cost sheet. See pages 3–5 for fixed cost allocation, inference, sensitivity and the four-week forecast.

