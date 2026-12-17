"""Time the original script and the new one in turn, and compare what they write.

The events in /app are first replaced by new ones, made here from another seed.
So a saved result is wrong, and a change to the shipped events has no effect.
Only the ratio between the two scripts counts, never the seconds.
"""
import csv
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, "/tests")
from make_events import CLOSED, DAYS, write_day  # noqa: E402

APP, EVENTS, OUT = Path("/app"), Path("/app/events"), Path("/app/out")
# Reading every day, but only the needed columns, gives about 5. One day gives 15 or more.
SPEEDUP = 8.0
ROUNDS = 3  # a busy machine can spoil one round, so the best one counts
DATES = ["2026-10-14", "2026-08-03"]

failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f": {detail}"))
    failures += not ok


def run(script: str, day: str) -> tuple[float, list | None, str]:
    """Seconds, the rows of the report, and the last thing it printed."""
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    before = set(APP.rglob("*"))
    start = time.perf_counter()
    try:
        done = subprocess.run([sys.executable, script, "--date", day], cwd=APP,
                              capture_output=True, text=True, timeout=60)
        error = done.stderr[-400:] if done.returncode else ""
    except subprocess.TimeoutExpired:
        error = "still running after 60 s"
    seconds = time.perf_counter() - start

    report, rows = OUT / f"report_{day}.csv", None
    if not error and report.exists():
        with report.open(newline="") as fh:
            rows = list(csv.reader(fh))
    # Nothing may be kept for the next run.
    for path in set(APP.rglob("*")) - before:
        if path.is_file():
            path.unlink()
    return seconds, rows, error


def same(got: list, want: list) -> bool:
    """Equal header and rows in the same order. 12 and 12.0 are the same number."""
    try:
        return got[0] == want[0] and (
            [[float(v) for v in r] for r in got[1:]]
            == [[float(v) for v in r] for r in want[1:]])
    except (IndexError, ValueError):
        return False


shutil.rmtree(EVENTS, ignore_errors=True)
for d in DAYS:
    write_day(EVENTS, d, seed=1)

for day in DATES:
    best = 0.0
    for _ in range(ROUNDS):
        old, want, error = run("/tests/original_report.py", day)
        assert want, f"the original script failed: {error}"
        new, got, error = run("/app/daily_report.py", day)
        if got is None or not same(got, want):
            break
        best = max(best, old / new)
        print(f"     {day}: {old:.1f} s before, {new:.1f} s now")
        if best >= SPEEDUP or best < 2:  # fast enough, or no hope
            break
    check(f"{day}: the script runs and writes the report", got is not None,
          error or f"no report_{day}.csv")
    if got is None:
        continue
    check(f"{day}: the report is the same", same(got, want),
          f"{len(got)} lines, expected {len(want)}, or other values")
    if same(got, want):
        check(f"{day}: at least {SPEEDUP:.0f} times faster", best >= SPEEDUP,
              f"{best:.1f} times")

day = CLOSED[1]
_, want, error = run("/tests/original_report.py", day)
assert want, f"the original script failed: {error}"
_, got, error = run("/app/daily_report.py", day)
check(f"{day}, a closed day: the script runs and writes the report", got is not None,
      error or f"no report_{day}.csv")
if got is not None:
    check(f"{day}, a closed day: the report is the same", same(got, want),
          f"{len(got)} lines, expected {len(want)}, or another header")

sys.exit(1 if failures else 0)
