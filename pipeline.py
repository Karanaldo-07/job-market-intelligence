"""Rebuild an India-only DuckDB warehouse and a small anonymous dashboard cube."""

import json
import logging
import re
from pathlib import Path

import duckdb
import pandas as pd

from source import CACHE, acquire

HUBS = [
    "Pune",
    "Bengaluru",
    "Hyderabad",
    "Mumbai",
    "Chennai",
    "Gurugram",
    "Noida",
    "Delhi",
    "Ahmedabad",
    "Kolkata",
]
RULES = [
    ("Data engineer", r"data engineer|etl developer|data architect"),
    ("Data science / ML", r"data scien|machine learning|\bai engineer|\bml engineer"),
    (
        "Analytics / BI",
        r"data analyst|business intelligence|power bi|analytics|business analyst",
    ),
]
ALIASES = {
    "aws": "AWS",
    "amazon web services": "AWS",
    "python": "Python",
    "sql": "SQL",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "java": "Java",
    "javascript": "JavaScript",
    "excel": "Excel",
    "microsoft excel": "Excel",
    "ms excel": "Excel",
    "tableau": "Tableau",
    "azure": "Azure",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "machine learning": "Machine learning",
    "spark": "Spark",
    "apache spark": "Spark",
    "react": "React",
    "react.js": "React",
    "git": "Git",
    "c++": "C++",
    "mysql": "MySQL",
    "linux": "Linux",
    "pandas": "pandas",
    "postgresql": "PostgreSQL",
}


def tags(value):
    return sorted(
        {
            ALIASES[t.strip().lower()]
            for t in value.split("|")
            if t.strip().lower() in ALIASES
        }
    )


def classify(title, role):
    for label, pattern in RULES:
        if re.search(pattern, title, re.I):
            return label
    return {
        "software-eng": "Software",
        "data": "Other data",
        "devops-cloud": "Cloud / DevOps",
        "finance": "Finance",
        "sales": "Sales",
        "marketing": "Marketing",
        "product": "Product",
        "operations": "Operations",
    }.get(role, "Other / unclassified")


def prepare(df):
    d = df[df.country == "IN"].drop_duplicates("posting_id").copy()
    if d.empty or d[["posting_id", "title", "posted_date"]].isna().any().any():
        raise ValueError("Missing required fields")
    d["posted"] = pd.to_datetime(d.posted_date, errors="raise")
    city = (
        d.city.fillna("Unknown")
        .str.strip()
        .replace(
            {
                "Bangalore": "Bengaluru",
                "Gurgaon": "Gurugram",
                "Mumbai City": "Mumbai",
                "New Delhi": "Delhi",
            }
        )
    )
    d["hub"] = city.where(city.isin(HUBS + ["Unknown"]), "Other cities")
    d["experience"] = (
        pd.cut(
            d.experience_years,
            [-1, 2, 5, 100],
            labels=["0–2 years", "3–5 years", "6+ years"],
        )
        .astype("string")
        .fillna("Unknown")
    )
    d["pay"] = d.salary_annual_usd.where(d.salary_annual_usd > 0)
    d["role_name"] = [classify(t, r) for t, r in zip(d.title, d.role.fillna(""))]
    d["tags"] = d.skills.fillna("").map(tags)
    return d[["posting_id", "posted", "hub", "experience", "pay", "role_name", "tags"]]


def warehouse(clean, db):
    db.register("clean", clean)
    db.execute(Path("warehouse.sql").read_text())
    for table in [
        "fact_job",
        "dim_role",
        "dim_city",
        "bridge_skill",
        "monthly",
        "skill_rank",
    ]:
        db.sql("select * from " + table).df().to_csv(
            CACHE / (table + ".csv"), index=False
        )
    # Keep salary values separate from the public cube. Only counts and totals are released.
    return db.sql("""WITH base AS (
 SELECT hub,role_name,experience,period,count(*) AS n,count(pay) AS paid,coalesce(sum(pay),0) AS wages
 FROM market GROUP BY ALL
 ), counts AS (
 SELECT hub,role_name,experience,period,skill,count(*) AS mentions
 FROM market JOIN bridge_skill USING(posting_id) GROUP BY ALL
 ), mapped AS (
 SELECT hub,role_name,experience,period,map(list(skill order by skill),list(mentions order by skill)) AS skills
 FROM counts GROUP BY ALL
 )
 SELECT * FROM base LEFT JOIN mapped USING(hub,role_name,experience,period) ORDER BY 1,2,3,4""").df()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    raw = pd.read_csv(acquire(), low_memory=False)
    clean = prepare(raw)
    db = duckdb.connect(str(CACHE / "market.duckdb"))
    out = warehouse(clean, db)
    cube = json.loads(out.to_json(orient="records"))
    assert sum(r["n"] for r in cube) == len(clean)
    report = dict(raw=len(raw), india=len(clean), hubs=HUBS, cube=cube)
    Path("report.json").write_text(json.dumps(report, separators=(",", ":")))
    logging.info("Loaded %d India rows", len(clean))
    print(
        db.sql(
            "select hub,count(*),count(pay),avg(pay) from market group by 1 order by 2 desc"
        ).fetchall()
    )
    print(
        db.sql(
            "select skill,count(*) from bridge_skill join market using(posting_id) where hub='Pune' group by 1 order by 2 desc limit 6"
        ).fetchall()
    )
    print(
        db.sql(
            "select * from skill_rank where role_name like 'Data%' and skill_rank<=3"
        ).fetchall()
    )
