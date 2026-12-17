"""Print the average tariff per region."""
import csv
import json
from collections import defaultdict
from pathlib import Path

here = Path(__file__).parent
about = json.loads((here / "tariffs.csv.json").read_text())
print(f"edition {about['settings']['EDITION']}, {about['rows']} tariffs")

rows = defaultdict(list)
with (here / "tariffs.csv").open() as fh:
    for row in csv.DictReader(fh):
        rows[row["region"]].append(int(row["cents"]))
for region in sorted(rows):
    print(f"{region},{len(rows[region])},{sum(rows[region]) / len(rows[region]):.2f}")
