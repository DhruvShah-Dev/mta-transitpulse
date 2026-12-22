# MTA AssetPulse

> Part of the [NYC mobility analytics hub](../../README.md). It is the planned maintenance view next to TransitPulse (reliability) and Holiday Demand (forecasting).

**Subway asset maintenance and reliability intelligence**

MTA AssetPulse is a planned data engineering and analytics portfolio project using public Metropolitan Transportation Authority data. Its goal is to help maintenance stakeholders identify recurring hot-car work orders, understand fleet reliability trends, assess data quality, and prioritize further investigation.

> **Project status:** Planning. The repository currently contains this project overview; no data pipelines, analysis, warehouse, dashboards, or orchestration have been implemented.

## Questions the project aims to answer

- Which subway cars and fleet classes appear repeatedly in hot-car work-order records?
- How do published work-order activity and fleet reliability trends change over time?
- What can the available data support when comparing maintenance activity, equipment age, and reliability?
- Which issues merit investigation, based on a transparent and documented prioritization method?

## Proposed public data sources

| Dataset | Intended use |
| --- | --- |
| [Subway Hot Car Work Orders](https://data.ny.gov/d/bx99-sb4y) | Primary maintenance activity source |
| [Subway Mean Distance Between Failures](https://data.ny.gov/d/e2qc-xgxs) | Published rolling-stock reliability measures |
| [MTA Subway Rolling Stock](https://data.ny.gov/d/kir5-i9xt) | Supporting fleet reference, subject to coverage review |

Source schemas, reporting periods, definitions, and join keys will be checked before analysis. Fleet-level reliability measures will not be presented as measurements for individual cars.

## Planned approach

1. **Source feasibility:** Profile the three datasets, document their grains and coverage, inspect quality issues, and decide which comparisons are valid.
2. **Data engineering:** Build repeatable Python and local PySpark ingestion, validation, and Bronze/Silver/Gold Parquet datasets.
3. **Warehouse and analysis:** Create an Oracle analytical model and validated SQL views; investigate recurring work orders and reliability patterns.
4. **Reporting:** Build Power BI views for maintenance, reliability, and data quality, with documented measures and limitations.
5. **Automation and release:** Add an Apache Airflow workflow, reconcile outputs across tools, and publish a portfolio case study.

The proposed tools are **Python, PySpark, Parquet, Oracle SQL, Power BI, and Apache Airflow**. This architecture is a plan and may change after source discovery.

## Evidence and interpretation

The public datasets do not represent the complete internal enterprise asset management system. Findings will distinguish observed work-order counts from asset failures and avoid unsupported claims about repair costs, labor productivity, closure time, failure probability, or financial return. Relationships between datasets will be reported only where their definitions and reporting grains support them.

## First milestone

The first planned deliverable is a source feasibility report covering schemas, row counts, date ranges, asset identifiers, candidate join keys, data-quality exceptions, and the business questions each source can answer. Implementation will begin after that review.

## Project context

This is an independent portfolio project based on publicly available data. It is **not affiliated with or endorsed by the MTA**.
