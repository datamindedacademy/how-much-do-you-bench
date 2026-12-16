#!/bin/bash
# The month comes from the command. A run writes next to the file and swaps it in
# at the end, so a crash leaves the old file as it was.
set -euo pipefail

python - <<'PY'
from pathlib import Path

path = Path("/app/export_month.py")
text = path.read_text()
text = text.replace("from datetime import datetime\n", "")
text = text.replace('[datetime.now().strftime("%Y-%m")]', "[month]")
start, end = text.index("is_new = not path"), text.index('print(f"')
text = text[:start] + '''part = path.with_suffix(".part")
with part.open("w", newline="") as fh:
    out = csv.writer(fh)
    out.writerow(["invoice_id", "customer", "issued_on", "amount"])
    out.writerows(rows)
part.replace(path)

''' + text[end:]
path.write_text(text)
PY

python /app/export_month.py 2026-02
python /app/export_month.py 2026-03
wc -l /app/exports/*.csv
