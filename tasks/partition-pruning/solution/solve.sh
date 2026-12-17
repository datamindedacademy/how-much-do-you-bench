#!/bin/bash
# The folders are named after the day, so only the folder of the asked day has to
# be opened. The sums stay as they were.
set -euo pipefail

python - <<'PY'
from pathlib import Path

path = Path("/app/daily_report.py")
text = path.read_text()
start, end = text.index("def load_events"), text.index("def main")
text = text[:start] + '''def load_events(day: str) -> pd.DataFrame:
    return pd.read_parquet(
        EVENTS,
        columns=["store_id", "visitor_id", "kind", "amount_cents"],
        filters=[("date", "==", day)],
    )


''' + text[end:]
text = text.replace("load_events()\n", "load_events(day)\n")
text = text.replace('    events = events[events["date"] == day]\n', "")
path.write_text(text)
PY

python /app/daily_report.py --date 2026-10-14
head -3 /app/out/report_2026-10-14.csv
