#!/bin/bash
# The sensors write UTC. Turn each moment into the time of the shop's own town
# before taking the date and the hour from it. Faro is in Portugal. The zone's
# own rules give the offset for that day.
set -euo pipefail

python - <<'PY'
from pathlib import Path

path = Path("/app/report.py")
text = path.read_text()
text = text.replace(
    "from read_csv('/app/door_events.csv')",
    """from (
        select shop, entered_at at time zone 'UTC' at time zone
            case shop when 'Faro' then 'Europe/Lisbon' else 'Europe/Brussels' end as entered_at
        from read_csv('/app/door_events.csv')
    )""",
)
path.write_text(text)
PY

python /app/report.py
head -12 /app/out/visits_by_hour.csv
