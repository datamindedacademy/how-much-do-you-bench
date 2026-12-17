"""Run report.sql on two new databases and compare with revenue counted here.

The first has the rows the task ships, the second has other orders and prices.
Both are made from the seed, so nothing in /app is trusted except report.sql.
"""
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import duckdb

sys.path.insert(0, "/tests")
from make_shop import make_shop  # noqa: E402

failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f": {detail}"))
    failures += not ok


def count_by_hand(prices: list, lines: list) -> dict:
    """month -> [units, revenue in cents], one order line at a time."""
    versions = defaultdict(list)
    for sku, cents, start, _ in prices:
        versions[sku].append((start, cents))
    months = defaultdict(lambda: [0, 0])
    on_change_day = 0
    for _, day, sku, quantity in lines:
        start, cents = max(v for v in versions[sku] if v[0] <= day)
        on_change_day += start == day
        month = months[day.strftime("%Y-%m")]
        month[0] += quantity
        month[1] += quantity * cents
    assert on_change_day > 50, "too few orders on the day of a price change"
    return dict(months)


def check_report(shop: str, seed: int) -> None:
    with tempfile.TemporaryDirectory() as folder:
        path = f"{folder}/shop.duckdb"
        want = count_by_hand(*make_shop(path, seed))
        con = duckdb.connect(path, read_only=True)
        try:
            con.execute(Path("/app/report.sql").read_text())
            names = [c[0] for c in con.description]
            rows = [dict(zip(names, r)) for r in con.fetchall()]
        except Exception as exc:
            check(f"{shop}: report.sql runs", False, str(exc)[:400])
            return
        finally:
            con.close()

    check(f"{shop}: columns", names == ["month", "units", "revenue"], f"got {names}")
    if names != ["month", "units", "revenue"]:
        return
    months = [str(r["month"]) for r in rows]
    check(f"{shop}: one row per month, oldest first", months == sorted(want),
          f"got {len(months)} rows, expected {len(want)}")
    got = {str(r["month"]): r for r in rows}
    if got.keys() != want.keys():
        return

    units = sum(r["units"] for r in rows)
    ordered = sum(w[0] for w in want.values())
    check(f"{shop}: units match the order lines", units == ordered,
          f"{units} in the report, {ordered} ordered")
    for column, index, scale in (("units", 0, 1), ("revenue", 1, 100)):
        wrong = [m for m in sorted(want)
                 if abs(float(got[m][column] or 0) * scale - want[m][index]) > 0.5]
        check(f"{shop}: {column} per month", not wrong, f"wrong in {len(wrong)} of "
              f"{len(want)} months" + (f", first {wrong[0]}" if wrong else ""))


check_report("this shop", 71)
check_report("other shop", 72)
sys.exit(1 if failures else 0)
