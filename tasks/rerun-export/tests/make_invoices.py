"""Make the invoices database and the two wrong export files.

Same seed, same rows, every build. Usage: python make_invoices.py <folder>
"""
import csv
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from random import Random

import duckdb

HEADER = ["invoice_id", "customer", "issued_on", "amount"]
FIRST_DAY, LAST_DAY = date(2025, 3, 1), date(2026, 4, 30)


def invoices() -> list:
    rng = Random(71)
    days = (LAST_DAY - FIRST_DAY).days + 1
    issued = sorted(FIRST_DAY + timedelta(days=rng.randrange(days)) for _ in range(42000))
    return [(100001 + i, f"customer-{rng.randrange(1, 900):03}", day,
             Decimal(rng.randrange(1500, 250000)) / 100)
            for i, day in enumerate(issued)]


def by_month() -> dict:
    months = {}
    for row in invoices():
        months.setdefault(row[2].isoformat()[:7], []).append(row)
    return months


def write_database(path: Path) -> None:
    path.unlink(missing_ok=True)
    csv_path = path.with_suffix(".tmp.csv")
    with csv_path.open("w", newline="") as fh:
        csv.writer(fh).writerows([HEADER, *invoices()])
    con = duckdb.connect(str(path))
    con.execute("""create table invoices (invoice_id integer primary key,
        customer varchar, issued_on date, amount decimal(10, 2))""")
    con.execute(f"insert into invoices from read_csv('{csv_path}', header = true)")
    con.close()
    csv_path.unlink()


def write_exports(folder: Path) -> None:
    """March with its first half twice, and April's invoices in February's file."""
    months = by_month()
    march = months["2026-03"]
    folder.mkdir(exist_ok=True)
    for month, rows in {"2026-02": months["2026-04"], "2026-03": march[:len(march) // 2] + march}.items():
        with (folder / f"invoices_{month}.csv").open("w", newline="") as fh:
            csv.writer(fh).writerows([HEADER, *rows])


if __name__ == "__main__":
    write_database(Path(sys.argv[1]) / "invoices.duckdb")
    write_exports(Path(sys.argv[1]) / "exports")
