"""Make the sign-up list, and the changes the front desk made after the load.

Same seed, same rows, every build.

Usage: python make_gym.py <members.csv>            write the sign-up list
       python make_gym.py --desk <gym.duckdb>      apply the desk's changes
"""
import csv
import sys
from datetime import date, timedelta
from random import Random

FIELDS = ["member_id", "name", "place", "phone", "joined", "note"]
FIRST = ["Amina", "Bart", "Chloe", "Daan", "Elif", "Femke", "Gilles", "Hanne",
         "Ibrahim", "Jana", "Kobe", "Lotte", "Milan", "Nora", "Oscar", "Paulien"]
LAST = ["Aerts", "Bakker", "Claes", "De Smet", "Evens", "Francois", "Goossens",
        "Hermans", "Jacobs", "Lemmens", "Maes", "Peeters", "Van Damme", "Wouters"]
PLACES = ["9000 Gent", "9100 Sint-Niklaas", "8420 De Haan", "2000 Antwerpen",
          "9840 De Pinte", "1348 Louvain-la-Neuve", "3000 Leuven", "8500 Kortrijk"]
NOTES = ["", "", "", "student rate", "pays per year", "family card"]


def person(rng: Random, member_id: int, first_day: date) -> list:
    return [
        member_id,
        f"{rng.choice(FIRST)} {rng.choice(LAST)}",
        rng.choice(PLACES),
        f"04{rng.randrange(70, 100)} {rng.randrange(100000, 1000000)}",
        (first_day + timedelta(days=rng.randrange(0, 300))).isoformat(),
        rng.choice(NOTES),
    ]


def signups() -> list:
    rng = Random(61)
    return [person(rng, 1001 + i, date(2024, 9, 1)) for i in range(2000)]


def after_desk() -> list:
    """The table as it is today: corrected rows, people who left, new people."""
    rng = Random(62)
    rows = {r[0]: [v if v != "" else None for v in r] for r in signups()}
    for member_id in rng.sample(sorted(rows), 320):
        field = rng.choice([2, 3, 5])
        rows[member_id][field] = {
            2: rng.choice(PLACES),
            3: f"04{rng.randrange(70, 100)} {rng.randrange(100000, 1000000)}",
            5: rng.choice(["knee injury, no treadmill", "lost key card",
                           "moved, new address checked", "pauses until spring"]),
        }[field]
    for member_id in rng.sample(sorted(rows), 35):
        del rows[member_id]
    for i in range(60):
        row = person(rng, 3001 + i, date(2025, 9, 1))
        rows[row[0]] = [v if v != "" else None for v in row]
    return [rows[k] for k in sorted(rows)]


if __name__ == "__main__":
    if sys.argv[1] == "--desk":
        import duckdb

        con = duckdb.connect(sys.argv[2])
        con.execute("delete from members")
        con.executemany("insert into members values (?, ?, ?, ?, ?, ?)", after_desk())
        con.close()
    else:
        with open(sys.argv[1], "w", newline="") as fh:
            out = csv.writer(fh)
            out.writerow(FIELDS)
            out.writerows(signups())
