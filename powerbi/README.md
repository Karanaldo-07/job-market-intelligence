# India hiring in Power BI Desktop

Open **India.pbip** with the adjacent report and model folders intact. Select **Home → Refresh** on first open. No network connection or account is needed for the embedded aggregate. Select Pune in the hub chart to filter the report. Clear the selection before comparing national totals.

The report uses an import model at city group × role × experience × month grain. The posting fact and skill bridge stay in DuckDB. Power Query expands a compressed JSON table of grouped counts from the import partition. See [model.bim](India.SemanticModel/model.bim) for the M query and DAX. The three technology measures count mentions independently, so a posting can contribute to several series.

- Postings sums Volume.
- Pay coverage divides Reported by Postings.
- Mean pay USD divides total annualized pay by the number of disclosures only when at least ten exist in context. This display rule does not remove selection bias.

To reproduce, run `python pipeline.py` and `python powerbi/build.py` from the repository root. The latter recreates report and model definitions from the public cube, so preserve any customized visuals separately. Refresh after reopening. Source and derived aggregates are subject to [Fliar Research's sample terms](https://fliarbi.com/datasets/job-postings-2026/) under CC BY-NC 4.0. January to June 2026 is a historical sample with changing coverage.

![Refreshed report in Power BI Desktop](desktop.jpg)
