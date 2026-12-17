"""Make the shop database: order lines over 18 months, and the price list.

Same seed, same rows, every build.

Usage: python make_shop.py <shop.duckdb>
"""
import sys
from datetime import date, timedelta
from random import Random

FIRST_DAY = date(2025, 5, 1)
DAYS = 549  # up to and including 31 October 2026
LINES = 120_000
PRODUCTS = 400


def make_prices(rng: Random) -> list:
    """(sku, price in cents, valid_from, valid_to), one row per version."""
    rows = []
    for i in range(PRODUCTS):
        sku = f"TEA-{1000 + i}"
        changes = rng.choice([1, 2, 3]) if rng.random() < 0.3 else 0
        days = sorted(rng.sample(range(30, DAYS - 20), changes))
        starts = [FIRST_DAY - timedelta(days=rng.randrange(20, 300))]
        starts += [FIRST_DAY + timedelta(days=d) for d in days]
        cents = rng.randrange(250, 6000)
        for start, end in zip(starts, starts[1:] + [None]):
            rows.append((sku, cents, start, end))
            cents = round(cents * rng.uniform(1.04, 1.25))
    # Now and then somebody enters the new price and leaves the old row open.
    closed = [i for i, row in enumerate(rows) if row[3]]
    for i in rng.sample(closed, 9):
        rows[i] = rows[i][:3] + (None,)
    rng.shuffle(rows)
    return rows


def make_lines(rng: Random) -> list:
    """(line_id, order_date, sku, quantity)"""
    return [
        (i + 1, FIRST_DAY + timedelta(days=rng.randrange(DAYS)),
         f"TEA-{1000 + rng.randrange(PRODUCTS)}", rng.choice([1, 1, 1, 2, 2, 3, 6]))
        for i in range(LINES)
    ]


def make_shop(path: str, seed: int = 71) -> tuple[list, list]:
    import duckdb
    import polars as pl

    rng = Random(seed)
    prices, lines = make_prices(rng), make_lines(rng)
    price_rows = pl.DataFrame(prices, schema=["sku", "cents", "valid_from", "valid_to"],
                              orient="row", infer_schema_length=None)
    line_rows = pl.DataFrame(lines, schema=["line_id", "order_date", "sku", "quantity"],
                             orient="row")
    con = duckdb.connect(path)
    con.execute("""
        create table price_list as
        select sku, (cents / 100)::decimal(8, 2) as price, valid_from, valid_to
        from price_rows
    """)
    con.execute("""
        create table order_lines as
        select line_id::integer as line_id, order_date, sku, quantity::integer as quantity
        from line_rows
    """)
    con.close()
    return prices, lines


if __name__ == "__main__":
    make_shop(sys.argv[1])
