"""Part 4: storage. Build a star schema from the silver data and load it into SQLite."""
import sqlite3
from pathlib import Path

import pandas as pd

SILVER_FILE = Path("data/silver/sensor_readings_silver.csv")
DB_FILE = Path("data/warehouse.db")

# The star schema: one fact table in the centre, two dimension tables around it
SCHEMA = """
DROP TABLE IF EXISTS fact_measurement;
DROP TABLE IF EXISTS dim_machine;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_machine (
    machine_id   INTEGER PRIMARY KEY,
    machine_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_date (
    date_id INTEGER PRIMARY KEY,      -- for example 20260101
    date    TEXT NOT NULL,
    year    INTEGER NOT NULL,
    month   INTEGER NOT NULL,
    day     INTEGER NOT NULL,
    weekday TEXT NOT NULL
);

CREATE TABLE fact_measurement (
    measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id     INTEGER NOT NULL REFERENCES dim_machine (machine_id),
    date_id        INTEGER NOT NULL REFERENCES dim_date (date_id),
    measured_at    TEXT NOT NULL,
    temperature    REAL NOT NULL
);
"""


def build_tables(df: pd.DataFrame):
    """Split the clean data into two dimension tables and one fact table."""
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Dimension: machines
    dim_machine = pd.DataFrame({"machine_name": sorted(df["machine"].unique())})
    dim_machine["machine_id"] = range(1, len(dim_machine) + 1)

    # Dimension: dates (one row per day)
    days = df["timestamp"].dt.normalize().drop_duplicates().sort_values()
    dim_date = pd.DataFrame({"day_value": days})
    dim_date["date_id"] = dim_date["day_value"].dt.strftime("%Y%m%d").astype(int)
    dim_date["date"] = dim_date["day_value"].dt.strftime("%Y-%m-%d")
    dim_date["year"] = dim_date["day_value"].dt.year
    dim_date["month"] = dim_date["day_value"].dt.month
    dim_date["day"] = dim_date["day_value"].dt.day
    dim_date["weekday"] = dim_date["day_value"].dt.day_name()

    # Fact: one row per measurement, with keys pointing to the dimensions
    fact = df.merge(dim_machine, left_on="machine", right_on="machine_name")
    fact["date_id"] = fact["timestamp"].dt.strftime("%Y%m%d").astype(int)
    fact["measured_at"] = fact["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")

    return (
        dim_machine[["machine_id", "machine_name"]],
        dim_date[["date_id", "date", "year", "month", "day", "weekday"]],
        fact[["machine_id", "date_id", "measured_at", "temperature"]],
    )


def main() -> None:
    if not SILVER_FILE.exists():
        raise SystemExit(f"Silver file not found: {SILVER_FILE}. Run clean.py first.")

    silver = pd.read_csv(SILVER_FILE)
    dim_machine, dim_date, fact = build_tables(silver)

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA)          # drop and recreate: safe to re-run
        dim_machine.to_sql("dim_machine", conn, if_exists="append", index=False)
        dim_date.to_sql("dim_date", conn, if_exists="append", index=False)
        fact.to_sql("fact_measurement", conn, if_exists="append", index=False)

        # Checks
        for table in ("dim_machine", "dim_date", "fact_measurement"):
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")

        orphans = conn.execute(
            """SELECT COUNT(*) FROM fact_measurement f
               LEFT JOIN dim_machine m ON f.machine_id = m.machine_id
               LEFT JOIN dim_date d ON f.date_id = d.date_id
               WHERE m.machine_id IS NULL OR d.date_id IS NULL"""
        ).fetchone()[0]
        assert len(fact) == len(silver), "Fact rows do not match silver rows!"
        assert orphans == 0, "Some fact rows have no matching dimension!"
        print("\nChecks passed: fact rows = silver rows, no orphan keys")

        print("\nPreview (fact joined with dimensions):")
        preview = pd.read_sql(
            """SELECT m.machine_name, d.date, d.weekday, f.measured_at, f.temperature
               FROM fact_measurement f
               JOIN dim_machine m ON f.machine_id = m.machine_id
               JOIN dim_date d ON f.date_id = d.date_id
               ORDER BY f.measured_at LIMIT 5""",
            conn,
        )
        print(preview.to_string(index=False))

    print(f"\nWarehouse saved to {DB_FILE}")


if __name__ == "__main__":
    main()