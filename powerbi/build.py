"""Embed the aggregated report as portable Power Query input in a Power BI project."""

import base64
import json
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P = ROOT / "India.Report"
M = ROOT / "India.SemanticModel"


def save(file, data):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def schema(name, v):
    return f"https://developer.microsoft.com/json-schemas/fabric/item/report/definition/{name}/{v}/schema.json"


def main():
    cube = json.loads((ROOT.parent / "report.json").read_text())["cube"]
    save(
        ROOT / "India.pbip",
        dict(
            version="1.0",
            artifacts=[dict(report=dict(path="India.Report"))],
            settings=dict(enableAutoRecovery=True),
        ),
    )
    save(M / "definition.pbism", dict(version="1.0", settings={}))
    save(
        P / "definition.pbir",
        dict(
            version="4.0",
            datasetReference=dict(byPath=dict(path="../India.SemanticModel")),
        ),
    )
    data = [
        [
            r["hub"],
            r["role_name"],
            r["experience"],
            r["period"],
            r["n"],
            r["paid"],
            int(r["wages"]),
            *[int((r["skills"] or {}).get(k, 0)) for k in ["Python", "SQL", "AWS"]],
        ]
        for r in cube
    ]
    blob = base64.b64encode(zlib.compress(json.dumps(data).encode())[2:-4]).decode()
    fields = [
        "Hub",
        "Role",
        "Experience",
        "Month",
        "Volume",
        "Reported",
        "USD",
        "PythonCount",
        "SQLCount",
        "AWSCount",
    ]
    source = [
        "let",
        f'    Rows = Json.Document(Binary.Decompress(Binary.FromText("{blob}", BinaryEncoding.Base64), Compression.Deflate)),',
        "    Data = Table.FromRows(Rows, {"
        + ", ".join('"' + k + '"' for k in fields)
        + "}),",
        "    Typed = Table.TransformColumnTypes(Data, {"
        + ", ".join(
            '{"' + k + '", ' + ("type text" if j < 4 else "Int64.Type") + "}"
            for j, k in enumerate(fields)
        )
        + "})",
        "in",
        "    Typed",
    ]
    measures = {
        "Postings": "SUM(Hiring[Volume])",
        "Pay coverage": "DIVIDE(SUM(Hiring[Reported]), [Postings])",
        "Mean pay USD": "IF(SUM(Hiring[Reported]) >= 10, DIVIDE(SUM(Hiring[USD]), SUM(Hiring[Reported])))",
        "Python mentions": "SUM(Hiring[PythonCount])",
        "SQL mentions": "SUM(Hiring[SQLCount])",
        "AWS mentions": "SUM(Hiring[AWSCount])",
    }
    table = dict(
        name="Hiring",
        columns=[
            dict(
                name=k,
                dataType="string" if j < 4 else "int64",
                sourceColumn=k,
                summarizeBy="none",
            )
            for j, k in enumerate(fields)
        ],
        partitions=[
            dict(name="Hiring", mode="import", source=dict(type="m", expression=source))
        ],
        measures=[
            dict(
                name=k,
                expression=v,
                formatString="0.0%" if k == "Pay coverage" else "#,0",
            )
            for k, v in measures.items()
        ],
    )
    save(
        M / "model.bim",
        dict(
            name="India",
            compatibilityLevel=1600,
            model=dict(
                culture="en-US",
                defaultPowerBIDataSourceVersion="powerBI_V3",
                sourceQueryCulture="en-US",
                tables=[table],
            ),
        ),
    )
    D = P / "definition"
    save(
        D / "version.json",
        {"$schema": schema("versionMetadata", "1.0.0"), "version": "2.0.0"},
    )
    save(
        D / "report.json",
        {
            "$schema": schema("report", "2.0.0"),
            "themeCollection": {
                "baseTheme": {
                    "name": "CY24SU06",
                    "reportVersionAtImport": "5.55",
                    "type": "SharedResources",
                }
            },
        },
    )
    page = "aabbccddeeff00000123"
    save(
        D / "pages/pages.json",
        {
            "$schema": schema("pagesMetadata", "1.0.0"),
            "pageOrder": [page],
            "activePageName": page,
        },
    )
    folder = D / "pages" / page
    save(
        folder / "page.json",
        {
            "$schema": schema("page", "1.4.0"),
            "name": page,
            "displayName": "India hiring  |  Jan – Jun 2026",
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        },
    )

    def proj(k):
        iscol = k in fields
        return dict(
            field={
                ("Column" if iscol else "Measure"): dict(
                    Expression=dict(SourceRef=dict(Entity="Hiring")), Property=k
                )
            },
            queryRef="Hiring." + k,
            nativeQueryRef=k,
            **({"active": True} if iscol else {}),
        )

    def visual(j, x, y, w, h, kind, roles, title):
        name = f"{j:020x}"
        q = {
            role: dict(
                projections=[
                    (proj(k) | {"active": True} if kind == "tableEx" else proj(k))
                    for k in items
                ]
            )
            for role, items in roles.items()
        }

        def lit(v):
            return dict(expr=dict(Literal=dict(Value=v)))

        obj = dict(
            title=[
                dict(
                    properties=dict(
                        show=lit("true"),
                        text=lit("'" + title + "'"),
                        fontSize=lit("14D"),
                    )
                )
            ]
        )
        save(
            folder / "visuals" / name / "visual.json",
            {
                "$schema": schema("visualContainer", "2.1.0"),
                "name": name,
                "position": dict(x=x, y=y, z=j * 1000, width=w, height=h, tabOrder=j),
                "visual": dict(
                    visualType=kind,
                    query=dict(queryState=q),
                    visualContainerObjects=obj,
                    drillFilterOtherVisuals=True,
                ),
            },
        )

    visual(
        1,
        12,
        8,
        610,
        340,
        "clusteredBarChart",
        dict(Category=["Hub"], Y=["Postings"]),
        "India  |  Sample postings by hub",
    )
    visual(
        2,
        642,
        8,
        625,
        340,
        "lineChart",
        dict(Category=["Month"], Y=["Python mentions", "SQL mentions", "AWS mentions"]),
        "Technology mentions  |  Jan to Jun 2026",
    )
    visual(
        3,
        12,
        362,
        826,
        346,
        "tableEx",
        dict(
            Values=[
                "Role",
                "Postings",
                "Python mentions",
                "SQL mentions",
                "Pay coverage",
                "Mean pay USD",
            ]
        ),
        "Role mix  |  Pay shown for 10+ disclosures",
    )
    visual(
        4,
        853,
        362,
        414,
        346,
        "clusteredColumnChart",
        dict(Category=["Experience"], Y=["Postings"]),
        "Required experience  |  Fliar sample",
    )


if __name__ == "__main__":
    main()
