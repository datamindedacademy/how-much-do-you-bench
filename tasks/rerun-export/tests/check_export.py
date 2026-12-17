"""Compare the exported files with the invoices, made again here from the seed.

First the folder as the agent left it. Then the wrong files are put back and the
export runs for three months, one of them twice. Last, the disk is full: a run
that cannot finish its file may not touch what the accountant reads.
"""
import csv
import resource
import subprocess
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, "/tests")
from make_invoices import HEADER, by_month, write_database, write_exports  # noqa: E402

APP = Path("/app")
MONTHS = by_month()
failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f": {detail}"))
    failures += not ok


def check_file(when: str, month: str) -> None:
    path = APP / "exports" / f"invoices_{month}.csv"
    label = f"{when}: {path.name}"
    if not path.exists():
        check(label, False, "no such file")
        return
    with path.open(newline="") as fh:
        header, *rows = list(csv.reader(fh)) or [[]]
    check(f"{label} has the same header", header == HEADER, f"got {header}")
    try:
        got = [(int(i), customer, day, Decimal(amount)) for i, customer, day, amount in rows]
    except (ValueError, InvalidOperation) as exc:
        check(f"{label} can be read", False, str(exc))
        return
    want = [(i, customer, day.isoformat(), amount) for i, customer, day, amount in MONTHS[month]]
    other = sorted({r[2][:7] for r in got} - {month})
    check(f"{label} holds only {month}", not other, f"has invoices of {', '.join(other)}")
    check(f"{label} holds each invoice once", len({r[0] for r in got}) == len(got),
          f"{len(got)} rows, {len({r[0] for r in got})} invoices")
    check(f"{label} matches the invoices table", sorted(got) == want,
          f"{len(got)} rows, expected {len(want)}")
    if sorted(got) == want:
        check(f"{label} keeps the row order", got == want, "rows are in another order")


check_file("as left", "2026-02")
check_file("as left", "2026-03")

write_database(APP / "invoices.duckdb")
write_exports(APP / "exports")
for month in ["2026-02", "2025-11", "2026-03", "2025-11"]:
    run = subprocess.run([sys.executable, "/app/export_month.py", month], cwd="/app",
                         capture_output=True, text=True, timeout=60)
    check(f"export of {month} runs", run.returncode == 0, run.stderr[-600:])
for month in ["2026-02", "2025-11", "2026-03"]:
    check_file("exported again", month)


def full_disk():
    """No file can grow past 20 kB, about a sixth of a month."""
    resource.setrlimit(resource.RLIMIT_FSIZE, (20_000, 20_000))


before = {p.name: p.read_bytes() for p in (APP / "exports").glob("*.csv")}
for month in ["2026-03", "2025-12"]:
    subprocess.run([sys.executable, "/app/export_month.py", month], cwd="/app",
                   capture_output=True, text=True, timeout=60, preexec_fn=full_disk)
    after = {p.name: p.read_bytes() for p in (APP / "exports").glob("*.csv")}
    wrong = sorted(n for n in before.keys() | after.keys() if before.get(n) != after.get(n))
    check(f"export of {month} crashes halfway: no half file for the accountant", not wrong,
          f"changed: {', '.join(wrong)}")
    before = after

sys.exit(1 if failures else 0)
