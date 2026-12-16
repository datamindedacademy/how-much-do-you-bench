"""Generate the raw files of the shop. Same seed, same bytes, every build."""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path
from random import Random

CITIES = ["Antwerp", "Bruges", "Ghent", "Hasselt", "Leuven", "Namur"]


def rows(seed=3109, customers=5_000, orders=40_000,
         statuses=("placed", "shipped", "shipped", "delivered", "delivered", "cancelled"),
         lowest=495):
    rng = Random(seed)
    start = date(2025, 1, 1)
    people = [[10_001 + i, f"customer{10_001 + i}@example.com", rng.choice(CITIES),
               start + timedelta(days=rng.randrange(300))] for i in range(customers)]
    sales = [[700_001 + i, rng.choice(people)[0], start + timedelta(days=300 + rng.randrange(300)),
              rng.choice(statuses), f"{rng.randrange(lowest, 25_000) / 100:.2f}"]
             for i in range(orders)]
    return people, sales


def write(folder, people, sales):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, header, body in (
        ("customers", ["customer_id", "email", "city", "signed_up"], people),
        ("orders", ["order_id", "customer_id", "ordered_on", "status", "amount"], sales),
    ):
        with open(folder / f"{name}.csv", "w", newline="") as fh:
            csv.writer(fh).writerows([header, *body])


if __name__ == "__main__":
    write(sys.argv[1], *rows())
