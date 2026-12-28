# India job market intelligence

Compare historical hiring signals across Indian technology hubs. Separate what employers mention from what the sample can reliably tell us about pay.

List under personal projects. This is AI-assisted work. Use these bullets after reproducing the results and checking that you can explain the code. No employment or production deployment is implied.

- Modeled 19,994 India postings using a DuckDB fact table, city and role dimensions and a skill bridge.
- Implemented CTEs, DENSE_RANK and LAG to compare technology tags and monthly posting counts.
- Built Power BI and Plotly reports with pay coverage checks for 1,483 Pune postings and other locations.

**Skills** — Python 3.12, pandas, NumPy, FastAPI, Plotly, pytest, DuckDB, SQL CTEs, window functions, dimensional modeling, Power BI, Power Query, DAX.

## Evidence

Of 19,994 Indian sample postings, 1,483 were in Pune. Pune had 215 Python, 151 SQL and 131 AWS mentions. Only 64 Pune postings disclosed pay. Historical noncommercial sample only. Changing monthly coverage makes growth claims unsafe. Counts do not represent current vacancies. Exact tag matching misses synonyms. Missing pay is selective and source annualization is taken as supplied.

## Tailor the emphasis

- **BI Analyst** — Demonstrate the DAX pay coverage measure and city cross-filter.
- **SQL Developer** — Explain how independent aggregates prevent a many-to-many overcount.
- **Data Engineer** — Trace the pinned sample through ingestion, dimensions and exports.
- **Business Analyst** — Explain salary selection bias before discussing hiring priorities.

[GitHub repository](https://github.com/Karanaldo-07/job-market-intelligence)
