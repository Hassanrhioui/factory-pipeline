"""Part 2: ingestion. Read the raw file and keep an untouched copy (bronze layer)."""
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/sensor_readings.csv")
BRONZE_FILE = Path("data/bronze/sensor_readings_bronze.csv")


def ingest(raw_file: Path) -> pd.DataFrame:
    """Read the raw CSV exactly as it is, and add two traceability columns."""
    # dtype=str: read everything as text, so nothing is changed or lost
    # keep_default_na=False: keep empty cells as "" instead of turning them into NaN
    df = pd.read_csv(raw_file, dtype=str, keep_default_na=False)
    df["ingested_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    df["source_file"] = raw_file.name
    return df


def profile(df: pd.DataFrame) -> None:
    """Print a quick health check of the data we just received."""
    print(f"Rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    print("\nFirst 5 rows:")
    print(df.head().to_string(index=False))

    print("\nEmpty values per column:")
    print((df == "").sum().to_string())

    numeric = pd.to_numeric(df["temperature"], errors="coerce")
    not_numbers = (numeric.isna() & (df["temperature"] != "")).sum()
    print(f"\nTemperatures that are not numbers: {not_numbers}")

    duplicates = df.duplicated(subset=["machine", "timestamp", "temperature"]).sum()
    print(f"Exact duplicate rows: {duplicates}")


def main() -> None:
    if not RAW_FILE.exists():
        raise SystemExit(f"Raw file not found: {RAW_FILE}. Run generate_data.py first.")

    df = ingest(RAW_FILE)
    profile(df)

    BRONZE_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(BRONZE_FILE, index=False)
    print(f"\nSaved {len(df)} rows to {BRONZE_FILE}")


if __name__ == "__main__":
    main()