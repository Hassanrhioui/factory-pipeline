"""Part 5: exposure. Run the SQL queries in analysis.sql and print the results."""
import re
import sqlite3
from pathlib import Path

import pandas as pd

DB_FILE = Path("data/warehouse.db")
SQL_FILE = Path("analysis.sql")


def load_queries(text: str) -> list[tuple[str, str]]:
    """Split the SQL file into (title, query) pairs using the '-- Qn: title' lines."""
    parts = re.split(r"^-- (Q\d+: .*)$", text, flags=re.MULTILINE)
    titles = parts[1::2]
    queries = [p.strip() for p in parts[2::2]]
    return list(zip(titles, queries))


def main() -> None:
    if not DB_FILE.exists():
        raise SystemExit(f"Warehouse not found: {DB_FILE}. Run load.py first.")

    queries = load_queries(SQL_FILE.read_text(encoding="utf-8"))
    with sqlite3.connect(DB_FILE) as conn:
        for title, sql in queries:
            print(f"\n{title}")
            print(pd.read_sql(sql, conn).to_string(index=False))


if __name__ == "__main__":
    main()