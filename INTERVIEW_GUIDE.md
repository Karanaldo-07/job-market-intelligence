# Interview guide · India Technology Hiring and Salary Coverage

## 30 seconds

Compare historical hiring signals across Indian technology hubs. Separate what employers mention from what the sample can reliably tell us about pay. Of 19,994 Indian sample postings, 1,483 were in Pune. Pune had 215 Python, 151 SQL and 131 AWS mentions. Only 64 Pune postings disclosed pay. For data engineering, SQL appeared in 129 tagged postings versus 123 for Python. For data science and ML, Python appeared in 284 versus 125 for SQL. Prioritize both for a broad portfolio. Use the disclosed-pay counts to judge whether comparisons are credible.

## Two-minute walkthrough

Compare technology skills, experience and pay coverage across Indian hiring hubs. Fliar Research Job Postings 2026, January–June sample, includes 100,009 rows and 17 fields across India and the US. All 19,994 India IDs were unique. The subset has 2,958 missing cities, 3,991 missing experience entries, 729 missing skill lists, 6,866 missing supplied roles and 18,938 missing salary values. Use posted date, title, city, supplied role, skill tags, years and annualized USD. No new scraping. Derived data is grouped and labels standardized.

Use title rules before falling back to publisher roles. Map common city aliases, bucket supplied years and match pipe-separated tags to a controlled vocabulary. The posting fact links city and role dimensions. A bridge stores unique posting–skill pairs. A CTE ranks skills with DENSE_RANK. LAG compares monthly volumes. Aggregate pay separately to avoid duplicating salaries when skills overlap. A compressed Power Query table feeds DAX measures from the same cube as the web app.

Of 19,994 Indian sample postings, 1,483 were in Pune. Pune had 215 Python, 151 SQL and 131 AWS mentions. Only 64 Pune postings disclosed pay. For data engineering, SQL appeared in 129 tagged postings versus 123 for Python. For data science and ML, Python appeared in 284 versus 125 for SQL. Prioritize both for a broad portfolio. Use the disclosed-pay counts to judge whether comparisons are credible. Historical noncommercial sample only. Changing monthly coverage makes growth claims unsafe. Counts do not represent current vacancies. Exact tag matching misses synonyms. Missing pay is selective and source annualization is taken as supplied.

I would open the application and demonstrate the following workflow. Select Pune and compare the two data role families. The web app hides means with fewer than ten disclosures. Open powerbi/India.pbip in Power BI Desktop and refresh the embedded model. Rebuild with python powerbi/build.py after updating report.json. The pipeline also writes cleaned CSV tables and a DuckDB file under .cache.

## Trace the implementation

Fliar sample → India subset → DuckDB star and bridge → Aggregate cube → Power BI and web

- `source.py` checks the SHA-256 digest before replacing a cached snapshot.
- `pipeline.py` builds [report.json](report.json). `warehouse.sql` defines the analytical model. See [Power BI](powerbi/README.md).
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

## Questions to answer at the keyboard

**1. What decision does the application support?**

Compare technology skills, experience and pay coverage across Indian hiring hubs.

**2. Where does the evidence come from?**

Fliar Research Job Postings 2026, January–June sample, includes 100,009 rows and 17 fields across India and the US. All 19,994 India IDs were unique. The subset has 2,958 missing cities, 3,991 missing experience entries, 729 missing skill lists, 6,866 missing supplied roles and 18,938 missing salary values. Use posted date, title, city, supplied role, skill tags, years and annualized USD. No new scraping. Derived data is grouped and labels standardized.

**3. How does a raw observation reach the screen?**

Fliar sample → India subset → DuckDB star and bridge → Aggregate cube → Power BI and web. The UI reads the generated report through /report.

**4. Why use a separate pipeline?**

A dashboard interaction should not trigger a new download or change the benchmark. The saved report gives everyone the same starting point.

**5. How can you detect an upstream change?**

source.check hashes the file, then compares it with the pinned digest. Inspect any mismatch before changing the pin.

**6. Why use FastAPI and Plotly together?**

FastAPI provides a typed HTTP boundary and a local JavaScript bundle. Plotly lets the reader inspect points without rerunning Python.

**7. What is the fact grain?**

Each fact row represents one distinct posting ID in India.

**8. How do you identify duplicates?**

Drop repeated posting IDs. Different IDs for the same real vacancy may remain.

**9. How does classify handle missing roles?**

It checks explicit job title patterns first and otherwise assigns the supplied family or a catch-all.

**10. Why separate skills?**

One job can mention several technologies. The bridge models this without duplicating the posting fact.

**11. Why exact token matching?**

A search for SQL as a substring would also match MySQL. This dictionary keeps them separate.

**12. What does DENSE_RANK do?**

It gives ties the same position without skipping the next rank within a role.

**13. What does LAG do here?**

It reads the previous observed month for a hub. Gaps may span more than one month.

**14. How do you compute pay coverage?**

Divide the number of positive reported salaries by all matching postings. DAX DIVIDE handles an empty denominator.

**15. Why avoid the mean of city means?**

A city with ten observations should have less weight than one with hundreds. Divide total pay by disclosure count.

**16. How does Power Query find the file?**

It decodes an embedded aggregate. No absolute path or external credentials are needed.

**17. Why keep Unknown?**

Excluding missing city or experience values would silently change the denominator.

**18. How is the report tested?**

The tests decompress the model input, check totals and compare Pune mentions with the warehouse benchmark.

**19. What did the measured run show?**

Of 19,994 Indian sample postings, 1,483 were in Pune. Pune had 215 Python, 151 SQL and 131 AWS mentions. Only 64 Pune postings disclosed pay.

**20. What would you tell a stakeholder?**

For data engineering, SQL appeared in 129 tagged postings versus 123 for Python. For data science and ML, Python appeared in 284 versus 125 for SQL. Prioritize both for a broad portfolio. Use the disclosed-pay counts to judge whether comparisons are credible.

**21. What restricts generalization?**

Historical noncommercial sample only. Changing monthly coverage makes growth claims unsafe. Counts do not represent current vacancies. Exact tag matching misses synonyms. Missing pay is selective and source annualization is taken as supplied.

**22. What alternative would you try?**

Validate role rules against a hand-labelled sample and report precision by role before adding more aliases.

**23. How do you verify a change?**

Run pytest, rebuild the report and compare both totals and denominators against the committed result. Join two skills to a single job and check that its pay is counted once.

**24. How do you know the demo is using your new result?**

Restart the process, download /report and compare it with report.json. Compare the Pune coverage measure against 64 divided by 1,483.

## Reproduce

From a clean checkout in Windows PowerShell, use Python 3.12 and run these commands in order.

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

Install uv first or use `python -m venv .venv` with Python 3.12 instead of line one. On Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. Open [the dashboard](http://127.0.0.1:8000) and [interactive API docs](http://127.0.0.1:8000/docs). Stop with Ctrl+C. The report is included for quick viewing. Run the pipeline before testing all features. Use `python source.py` in the activated environment to refresh the pinned input. Investigate any checksum change before updating it. Restart the server after rebuilding.
