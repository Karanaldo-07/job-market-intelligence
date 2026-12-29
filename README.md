# India Technology Hiring and Salary Coverage

Compare historical hiring signals across Indian technology hubs. Separate what employers mention from what the sample can reliably tell us about pay.

**Of 19,994 Indian sample postings, 1,483 were in Pune. Pune had 215 Python, 151 SQL and 131 AWS mentions. Only 64 Pune postings disclosed pay.**

![Running dashboard](dashboard.png)

## What the analysis supports

For data engineering, SQL appeared in 129 tagged postings versus 123 for Python. For data science and ML, Python appeared in 284 versus 125 for SQL. Prioritize both for a broad portfolio. Use the disclosed-pay counts to judge whether comparisons are credible.

## Pipeline

```mermaid
flowchart LR
  N0["Fliar sample"] --> N1["India subset"] --> N2["DuckDB star and bridge"] --> N3["Aggregate cube"] --> N4["Power BI and web"]
```

Use title rules before falling back to publisher roles. Map common city aliases, bucket supplied years and match pipe-separated tags to a controlled vocabulary. The posting fact links city and role dimensions. A bridge stores unique posting–skill pairs. A CTE ranks skills with DENSE_RANK. LAG compares monthly volumes. Aggregate pay separately to avoid duplicating salaries when skills overlap. A compressed Power Query table feeds DAX measures from the same cube as the web app.

**Stack** — Python 3.12, pandas, NumPy, FastAPI, Plotly, pytest, DuckDB, SQL CTEs, window functions, dimensional modeling, Power BI, Power Query, DAX.

## Data and attribution

[Fliar Research • Job Postings 2026 sample • CC BY-NC 4.0](https://fliarbi.com/datasets/job-postings-2026/)

Fliar Research Job Postings 2026, January–June sample, includes 100,009 rows and 17 fields across India and the US. All 19,994 India IDs were unique. The subset has 2,958 missing cities, 3,991 missing experience entries, 729 missing skill lists, 6,866 missing supplied roles and 18,938 missing salary values. Use posted date, title, city, supplied role, skill tags, years and annualized USD. No new scraping. Derived data is grouped and labels standardized.

[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) limits this sample and adapted data to attributed noncommercial use. These terms cover data and applicable derivatives separately from the MIT code license. Tracked data outputs are limited to analytical summaries and, for sales, product-level weekly totals and forecasts. The raw download stays in `.cache`.

## Run locally

From a clean checkout in Windows PowerShell, use Python 3.12 and run these commands in order.

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

Install uv first or use `python -m venv .venv` with Python 3.12 instead of line one. On Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. Open [the dashboard](http://127.0.0.1:8000) and [interactive API docs](http://127.0.0.1:8000/docs). Stop with Ctrl+C. The report is included for quick viewing. Run the pipeline before testing all features. Use `python source.py` in the activated environment to refresh the pinned input. Investigate any checksum change before updating it. Restart the server after rebuilding.

Select Pune and compare the two data role families. The web app hides means with fewer than ten disclosures. Open powerbi/India.pbip in Power BI Desktop and refresh the embedded model. Rebuild with python powerbi/build.py after updating report.json. The pipeline also writes cleaned CSV tables and a DuckDB file under .cache.

## Validation and scope

Local pytest run — 5 passed with warnings treated as errors. Edge was used to exercise the local interface. Hosted checks run separately. Historical noncommercial sample only. Changing monthly coverage makes growth claims unsafe. Counts do not represent current vacancies. Exact tag matching misses synonyms. Missing pay is selective and source annualization is taken as supplied.

**Next experiment** — Validate role rules against a hand-labelled sample and report precision by role before adding more aliases.

## Repository map

- `source.py` checks the SHA-256 digest before replacing a cached snapshot.
- `pipeline.py` builds [report.json](report.json). `warehouse.sql` defines the analytical model. See [Power BI](powerbi/README.md).
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

[Learning path](LEARNING_GUIDE.md) · [Interview practice](INTERVIEW_GUIDE.md) · [Résumé notes](RESUME_GUIDE.md)

[Karan Sampat Bise](https://github.com/Karanaldo-07) · [MIT code license](LICENSE)

**Data Analytics Project** · Personal portfolio work. AI tools supported development and documentation.
