# Learning guide · India Technology Hiring and Salary Coverage

Start with Python functions, DataFrame indexing, HTTP and basic probability. Review DuckDB, SQL CTEs, window functions, dimensional modeling, Power BI, Power Query, DAX. Keep a copy of the baseline report before experimenting.

## 1. Understand the observation

Fliar Research Job Postings 2026, January–June sample, includes 100,009 rows and 17 fields across India and the US. All 19,994 India IDs were unique. The subset has 2,958 missing cities, 3,991 missing experience entries, 729 missing skill lists, 6,866 missing supplied roles and 18,938 missing salary values. Use posted date, title, city, supplied role, skill tags, years and annualized USD. No new scraping. Derived data is grouped and labels standardized.

## 2. Trace the code in execution order

- `source.py` checks the SHA-256 digest before replacing a cached snapshot.
- `pipeline.py` builds [report.json](report.json). `warehouse.sql` defines the analytical model. See [Power BI](powerbi/README.md).
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

## 3. Work through the reasoning

Use title rules before falling back to publisher roles. Map common city aliases, bucket supplied years and match pipe-separated tags to a controlled vocabulary. The posting fact links city and role dimensions. A bridge stores unique posting–skill pairs. A CTE ranks skills with DENSE_RANK. LAG compares monthly volumes. Aggregate pay separately to avoid duplicating salaries when skills overlap. A compressed Power Query table feeds DAX measures from the same cube as the web app.

**7. What is the fact grain?**

Each fact row represents one distinct posting ID in India.

**8. How do you identify duplicates?**

Drop repeated posting IDs. Different IDs for the same real vacancy may remain.

**9. How does classify handle missing roles?**

It checks explicit job title patterns first and otherwise assigns the supplied family or a catch-all.

**10. Why separate skills?**

One job can mention several technologies. The bridge models this without duplicating the posting fact.



## 4. Run your own copy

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

## 5. Exercises

1. Join two skills to a single job and check that its pay is counted once.
2. Compare the Pune coverage measure against 64 divided by 1,483.
3. Extend the alias dictionary and rerun the warehouse, then regenerate the Power BI model.
4. Validate role rules against a hand-labelled sample and report precision by role before adding more aliases.

## Self-check

- [ ] I can sketch Fliar sample → India subset → DuckDB star and bridge → Aggregate cube → Power BI and web from memory.
- [ ] I can explain the denominator behind this result — Of 19,994 Indian sample postings, 1,483 were in Pune. Pune had 215 Python, 151 SQL and 131 AWS mentions. Only 64 Pune postings disclosed pay.
- [ ] I can change one input, predict the direction of the change and test it.
- [ ] I can explain the main caveat in my own words — Historical noncommercial sample only. Changing monthly coverage makes growth claims unsafe. Counts do not represent current vacancies. Exact tag matching misses synonyms. Missing pay is selective and source annualization is taken as supplied.
