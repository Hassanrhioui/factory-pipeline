"""Part 1: create a small, messy sensor file (our 'source system')."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)  # same data every run, so results are repeatable

OUT = Path("data/raw/sensor_readings.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

machines = ["M1", "M2", "M3", "M4"]
start = datetime(2026, 1, 1, 8, 0)

rows = []
for i in range(200):
    machine = random.choice(machines)
    timestamp = (start + timedelta(minutes=i * 5)).strftime("%Y-%m-%d %H:%M:%S")
    temperature = round(random.gauss(70, 3), 1)
    rows.append([machine, timestamp, temperature])

# Make the data messy, like real life
rows[10][2] = ""                       # missing temperature
rows[20][2] = "abc"                    # text instead of a number
rows[30][2] = 999                      # impossible value
rows[40][0] = "m2"                     # inconsistent machine name
rows[50][1] = "2026/01/01 20:00:00"    # different date format
rows[60][2] = -50                      # impossible value
for _ in range(5):                     # duplicate rows
    rows.append(list(random.choice(rows)))

with OUT.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["machine", "timestamp", "temperature"])
    writer.writerows(rows)

print(f"Created {OUT} with {len(rows)} rows")