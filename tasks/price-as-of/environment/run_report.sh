#!/bin/bash
# Run report.sql on the shop database and write the result as CSV.
set -euo pipefail
mkdir -p /app/out

python - <<'PY'
from pathlib import Path

import duckdb

con = duckdb.connect("/app/shop.duckdb", read_only=True)
con.execute(Path("/app/report.sql").read_text())
con.pl().write_csv("/app/out/revenue_by_month.csv")
PY
