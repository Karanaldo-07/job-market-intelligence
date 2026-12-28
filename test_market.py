import json

import duckdb
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import app
from pipeline import classify, prepare, tags, warehouse


def test_tagging():
    assert tags("powerbi|Power BI|sql|mysql") == ["MySQL", "Power BI", "SQL"]
    assert classify("Lead Data Engineer", "software-eng") == "Data engineer"


def test_filters():
    row = dict(
        country="IN",
        posting_id="a",
        title="Analyst",
        posted_date="2026-01-01",
        city="Bangalore",
        experience_years=2,
        salary_annual_usd=0,
        role="data",
        skills="python|sql",
    )
    d = prepare(pd.DataFrame([row, row, row | {"country": "US", "posting_id": "b"}]))
    assert len(d) == 1 and d.hub.iloc[0] == "Bengaluru" and d.pay.isna().all()
    with pytest.raises(ValueError):
        prepare(pd.DataFrame([row | {"posting_id": None}]))


def test_grain(tmp_path, monkeypatch):
    import pipeline

    monkeypatch.setattr(pipeline, "CACHE", tmp_path)
    x = pd.DataFrame(
        dict(
            posting_id=["a"],
            posted=pd.to_datetime(["2026-04-01"]),
            hub=["Pune"],
            role_name=["Data"],
            pay=[100],
            experience=["Unknown"],
            tags=[["SQL", "Python"]],
        )
    )
    d = warehouse(x, duckdb.connect())
    assert d.n.sum() == 1 and d.wages.sum() == 100


def test_public_cube():
    d = TestClient(app).get("/report").json()
    assert sum(r["n"] for r in d["cube"]) == 19994
    assert sum(r["paid"] for r in d["cube"] if r["hub"] == "Pune") == 64
    assert all(
        r["paid"] <= r["n"] and all(v <= r["n"] for v in (r["skills"] or {}).values())
        for r in d["cube"]
    )


def test_powerbi():
    import base64
    import re
    import zlib
    from pathlib import Path

    model = json.loads(Path("powerbi/India.SemanticModel/model.bim").read_text())
    query = model["model"]["tables"][0]["partitions"][0]["source"]["expression"]
    data = json.loads(
        zlib.decompress(
            base64.b64decode(re.search(r'FromText\("([^"]+)', " ".join(query))[1]), -15
        )
    )
    assert (
        sum(r[4] for r in data) == 19994
        and sum(r[7] for r in data if r[0] == "Pune") == 215
    )
