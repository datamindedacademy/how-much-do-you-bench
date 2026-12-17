"""Write the invoices of one month to a CSV file for the accountant.

Usage: python /app/export_month.py 2026-03
"""
import csv
import sys
from datetime import datetime
from pathlib import Path

import duckdb

month = sys.argv[1]
path = Path(f"/app/exports/invoices_{month}.csv")

con = duckdb.connect("/app/invoices.duckdb", read_only=True)
rows = con.execute("""
    select invoice_id, customer, issued_on, amount
    from invoices
    where strftime(issued_on, '%Y-%m') = ?
    order by invoice_id
""", [datetime.now().strftime("%Y-%m")]).fetchall()
con.close()

is_new = not path.exists()
with path.open("a", newline="") as fh:
    out = csv.writer(fh)
    if is_new:
        out.writerow(["invoice_id", "customer", "issued_on", "amount"])
    out.writerows(rows)

print(f"{len(rows)} invoices written to {path}")
