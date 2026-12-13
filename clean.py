"""Part 3: transformation. Clean the bronze data and write the silver layer.

Rows that break a rule are not silently deleted: they go to a 'rejected' file
with the reason, so every row is accounted for.
"""
from pathlib import Path

import pandas as pd

BRONZE_FILE = Path("data/bronze/sensor_readings_bronze.csv")
SILVER_FILE = Path("data/silver/sensor_readings_silver.csv")
REJECTED_FILE = Path("data/rejected/sensor_readings_rejected.csv")

# Business rule (an assumption for this project): valid temperatures
MIN_TEMP = 0.0
MAX_TEMP = 120.0


def mark(df: pd.DataFrame, mask: pd.Series, reason: str) -> None:
    """Give a reason to rows that match the mask and have no reason yet."""
    df.loc[mask & (df["reject_reason"] == ""), "reject_reason"] = reason


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Standardise machine names: " m2 " -> "M2"
    df["machine"] = df["machine"].str.strip().str.upper()

    # 2. Convert types. Bad values become NaT / NaN instead of crashing.
    df["timestamp_clean"] = pd.to_datetime(df["timestamp"], format="mixed", errors="coerce")
    df["temperature_clean"] = pd.to_numeric(df["temperature"], errors="coerce")

    # 3. Apply the rules, one reason per rejected row (first rule wins)
    df["reject_reason"] = ""
    mark(df, df["timestamp_clean"].isna(), "invalid timestamp")
    mark(df, df["temperature_clean"].isna(), "missing or non-numeric temperature")
    out_of_range = ~df["temperature_clean"].between(MIN_TEMP, MAX_TEMP)
    mark(df, out_of_range, f"temperature outside {MIN_TEMP}-{MAX_TEMP}")
    duplicated = df.duplicated(subset=["machine", "timestamp_clean", "temperature_clean"])
    mark(df, duplicated, "duplicate row")
    return df


def main() -> None:
    if not BRONZE_FILE.exists():
        raise SystemExit(f"Bronze file not found: {BRONZE_FILE}. Run ingest.py first.")

    raw = pd.read_csv(BRONZE_FILE, dtype=str, keep_default_na=False)
    checked = clean(raw)

    rejected = checked[checked["reject_reason"] != ""]
    good = checked[checked["reject_reason"] == ""]

    silver = pd.DataFrame({
        "machine": good["machine"],
        "timestamp": good["timestamp_clean"].dt.strftime("%Y-%m-%d %H:%M:%S"),
        "temperature": good["temperature_clean"],
        "ingested_at": good["ingested_at"],
        "source_file": good["source_file"],
    }).sort_values(["timestamp", "machine"])

    rejected_out = rejected[["machine", "timestamp", "temperature", "reject_reason"]]

    for path in (SILVER_FILE, REJECTED_FILE):
        path.parent.mkdir(parents=True, exist_ok=True)
    silver.to_csv(SILVER_FILE, index=False)
    rejected_out.to_csv(REJECTED_FILE, index=False)

    # Data quality report
    print(f"Rows in (bronze):   {len(raw)}")
    print(f"Rows kept (silver): {len(silver)}")
    print(f"Rows rejected:      {len(rejected_out)}")
    print("\nRejected by reason:")
    print(rejected_out["reject_reason"].value_counts().to_string())

    # Sanity check: every row must be either kept or rejected
    assert len(raw) == len(silver) + len(rejected_out), "Row counts do not add up!"
    print("\nCheck passed: rows in = rows kept + rows rejected")


if __name__ == "__main__":
    main()