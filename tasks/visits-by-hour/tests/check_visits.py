"""Run the report on two exports and count the visits again here.

The first export is the one in the image, the second is from another season.
Both are made here, so an edited door_events.csv does not matter.
"""
import csv
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, "/tests")
from make_events import ZONES, events, shipped, write  # noqa: E402

EVENTS = Path("/app/door_events.csv")
REPORT = Path("/app/out/visits_by_hour.csv")
COLUMNS = ["shop", "date", "hour", "visits"]

failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f": {detail}"))
    failures += not ok


def count(rows: list) -> dict:
    visits = Counter()
    for _, shop, at in rows:
        local = datetime.fromisoformat(at).replace(tzinfo=timezone.utc).astimezone(ZoneInfo(ZONES[shop]))
        visits[shop, local.date().isoformat(), local.hour] += 1
    return dict(visits)


def check_report(name: str, rows: list) -> None:
    write(str(EVENTS), rows)
    REPORT.unlink(missing_ok=True)
    run = subprocess.run([sys.executable, "/app/report.py"], cwd="/app",
                         capture_output=True, text=True, timeout=100)
    check(f"{name}: report.py runs", run.returncode == 0, run.stderr[-600:])
    if not REPORT.exists():
        check(f"{name}: the report is written", False, f"no {REPORT}")
        return
    with REPORT.open(newline="") as fh:
        header, *lines = list(csv.reader(fh)) or [[]]
    check(f"{name}: columns", header == COLUMNS, f"got {header}")
    try:
        got = {(shop, day, int(hour)): int(visits) for shop, day, hour, visits in lines}
    except ValueError as exc:
        check(f"{name}: every line can be read", False, str(exc))
        return
    want = count(rows)
    check(f"{name}: one row per shop, date and hour", len(got) == len(lines),
          f"{len(lines)} rows, {len(got)} different")
    check(f"{name}: every event counted once", sum(got.values()) == len(rows),
          f"{sum(got.values())} visits, {len(rows)} events")
    wrong = [k for k in want.keys() | got.keys() if want.get(k) != got.get(k)]
    check(f"{name}: visits per hour", not wrong,
          f"{len(wrong)} of {len(want)} shop hours are wrong, in {', '.join(sorted({k[0] for k in wrong}))}")


check_report("this export", shipped())
check_report("another export", events(42, date(2027, 1, 11), 42, 60_000))
write(str(EVENTS), shipped())

sys.exit(1 if failures else 0)
