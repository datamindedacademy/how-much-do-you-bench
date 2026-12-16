"""Run the agent's project on good and bad raw files, and look only at whether
`dbt build` passes. How the tests are written does not matter.

Every bad set is today's data with one thing changed. A build counts as "caught"
only when dbt ran to the end and reported a failed node. A build that cannot run
at all also breaks the two good sets, which have to pass.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, "/tests")
from generate_data import rows, write

PROJECT = Path("/app/shop")
WORK = Path("/tmp/check")
WAREHOUSE = WORK / "shop.duckdb"
RESULTS = WORK / "target" / "run_results.json"

failures = 0


def check(label, ok, detail=""):
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f"\n{detail}"), flush=True)
    failures += not ok


def build(people, orders):
    """Returns "passed", "caught" or "crashed", and the output of dbt."""
    write(PROJECT / "raw", people, orders)
    WAREHOUSE.unlink(missing_ok=True)
    RESULTS.unlink(missing_ok=True)
    run = subprocess.run(
        ["dbt", "build", "--profiles-dir", str(WORK), "--target-path", str(RESULTS.parent),
         "--log-path", str(WORK / "logs")],
        cwd=PROJECT, capture_output=True, text=True,
    )
    log = (run.stdout + run.stderr)[-1500:]
    if run.returncode == 0:
        return "passed", log
    nodes = json.loads(RESULTS.read_text())["results"] if RESULTS.is_file() else []
    bad = any(n["status"] in ("fail", "error") for n in nodes)
    return ("caught" if run.returncode == 1 and bad else "crashed"), log


def output_is_right(people, orders):
    """fct_orders still holds every order with the city of its customer."""
    city = {p[0]: p[2] for p in people}
    want = sorted((o[0], o[1], city[o[1]], str(o[2]), o[3], o[4]) for o in orders)
    try:
        with duckdb.connect(str(WAREHOUSE), read_only=True) as con:
            got = con.execute(
                "select order_id, customer_id, city, ordered_on::varchar, status, amount::varchar"
                " from fct_orders order by order_id").fetchall()
    except duckdb.Error:
        return False
    return got == want


def changed(column, value):
    """Today's files with one value of one order replaced."""
    people, orders = rows()
    orders[12_345][column] = value
    return people, orders


def without_a_day():
    """Today's files, but the orders of one day did not come along."""
    people, orders = rows()
    day = orders[12_345][2]
    return people, [o for o in orders if o[2] != day]


shutil.rmtree(WORK, ignore_errors=True)
WORK.mkdir(parents=True)
(WORK / "profiles.yml").write_text(
    "shop:\n  target: dev\n  outputs:\n    dev:\n      type: duckdb\n"
    f"      path: {WAREHOUSE}\n      threads: 2\n")

today = rows()
result, log = build(*today)
check("today's files pass", result == "passed", log)
check("fct_orders is unchanged", result == "passed" and output_is_right(*today),
      "  it no longer returns the same rows")

people, orders = rows()
twice = (people + [people[orders[0][1] - people[0][0]]], orders)
for label, data in {
    "a customer that is in the file twice": twice,
    "an order without a number": changed(0, ""),
    "an order of an unknown customer": changed(1, 99_999),
    "an order with an unknown status": changed(3, "lost"),
    "an order without a status": changed(3, ""),
    "an order with a negative amount": changed(4, "-12.50"),
    "a day whose orders are missing": without_a_day(),
}.items():
    result, log = build(*data)
    check(f"the build fails on {label}", result == "caught", f"  the build {result}")

# Next month: other customers, more orders, and every value the rules allow.
later = rows(seed=77, customers=5_600, orders=43_000, lowest=0,
             statuses=("placed", "shipped", "delivered", "returned", "cancelled"))
later[1][0][4] = "0.00"
result, log = build(*later)
check("other files that follow the rules pass", result == "passed", log)

sys.exit(1 if failures else 0)
