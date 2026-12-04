import csv
import json
from pathlib import Path

input_file = Path("/data/input/customers.csv")
output_file = Path("/data/output/processed_customers.csv")

with input_file.open("r", newline="", encoding="utf-8-sig") as source:
    reader = csv.DictReader(source)
    rows = list(reader)

for row in rows:
    row["name"] = row["name"].strip().upper()

with output_file.open("w", newline="", encoding="utf-8") as destination:
    writer = csv.DictWriter(destination, fieldnames=["id", "name", "city"])
    writer.writeheader()
    writer.writerows(rows)

print(f"Successfully processed {len(rows)} customer records.")

report = {
    "metrics": {
        "source_records": len(rows),
        "processed_records": len(rows),
        "records_removed": 0,
    },
    "output_file": "processed_customers.csv",
}

report_file = Path("/data/output/.datapulse_execution_report.json")

with report_file.open("w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)
