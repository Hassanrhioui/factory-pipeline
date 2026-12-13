# Factory Sensor Pipeline

![CI](https://github.com/Hassanrhioui/factory-pipeline/actions/workflows/ci.yml/badge.svg)

A small end-to-end data pipeline built to learn data engineering. It takes messy sensor readings from factory machines, cleans them, stores them in a star schema and answers analytical questions with SQL.

> This is a practice project with generated sample data. It is not a production system.

## Architecture

```mermaid
flowchart LR
    A[Raw CSV<br/>messy sensor data] --> B[Ingestion<br/>bronze layer]
    B --> C[Transformation<br/>silver layer + rejected rows]
    C --> D[Storage<br/>star schema in SQLite]
    D --> E[Exposure<br/>SQL analysis]
```

## Layers

| Layer | File | What it contains |
|---|---|---|
| Raw | `generate_data.py` | A messy CSV: missing values, text in number columns, impossible values, mixed date formats, duplicates |
| Bronze | `ingest.py` | An untouched copy of the raw data, plus `ingested_at` and `source_file` for traceability, and a data profile |
| Silver | `clean.py` | Clean, typed data. Rows that break a rule go to a separate rejected file with the reason |
| Gold | `load.py` | A star schema: `fact_measurement`, `dim_machine`, `dim_date` |
| Analysis | `analysis.sql`, `analyze.py` | Joins, aggregations, `HAVING` with a subquery, `RANK()` and `LAG()` window functions |

## Data quality rules

- Machine names are standardised (`m2` becomes `M2`).
- Mixed date formats are repaired when possible.
- Missing or non-numeric temperatures are rejected.
- Temperatures outside 0 to 120 are rejected (an assumption for this project).
- Duplicate readings are rejected.
- Every run checks that rows in = rows kept + rows rejected.

## Tech stack

Python, Pandas, SQL (SQLite), pytest, Git, GitHub Actions.

## Project structure

```text
factory-pipeline/
  generate_data.py      create the messy source file
  ingest.py             bronze layer and data profile
  clean.py              silver layer and rejected rows
  load.py               star schema and warehouse load
  analysis.sql          analysis queries
  analyze.py            runs the queries
  tests/                unit tests (pytest)
  .github/workflows/    CI: tests + full pipeline run
  requirements.txt
```

## How to run

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python generate_data.py
python ingest.py
python clean.py
python load.py
python analyze.py
pytest
```

Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python generate_data.py && python ingest.py && python clean.py && python load.py && python analyze.py
pytest
```

## Tests and CI

Unit tests cover the cleaning rules and the star schema build. A GitHub Actions workflow runs the tests and the full pipeline on every push.

## Limitations and next steps

- SQLite is used for simplicity. The same model would move to PostgreSQL or a cloud warehouse such as Snowflake.
- The data is small and generated. Large volumes would need Spark or Databricks.
- The pipeline runs by hand. A real one would be scheduled with an orchestrator such as Azure Data Factory or Airflow.
- The load is a full refresh. An incremental load would be better at scale.
- Ingestion and the SQL queries are not covered by tests yet.