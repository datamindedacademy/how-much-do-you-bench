"""Make a door sensor export. Same seed, same rows.

Usage: python make_events.py <door_events.csv>
"""
import csv
import sys
from datetime import date, datetime, time, timedelta, timezone
from random import Random
from zoneinfo import ZoneInfo

SHOPS = {"Gent": 5, "Leuven": 4, "Faro": 3}
ZONES = {"Gent": "Europe/Brussels", "Leuven": "Europe/Brussels", "Faro": "Europe/Lisbon"}
# How busy each opening hour is, 09:00 to 17:00.
BUSY = [2, 3, 4, 6, 5, 4, 5, 8, 7]


def events(seed: int, first_day: date, days: int, count: int) -> list:
    rng = Random(seed)
    rows = []
    for _ in range(count):
        shop = rng.choices(list(SHOPS), SHOPS.values())[0]
        day = first_day + timedelta(days=rng.randrange(days))
        hour = rng.choices(range(9, 18), BUSY)[0]
        at = datetime.combine(day, time(hour, rng.randrange(60), rng.randrange(60)), ZoneInfo(ZONES[shop]))
        rows.append((at.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), shop))
    rows.sort()
    return [(i, shop, at) for i, (at, shop) in enumerate(rows, 1)]


def write(path: str, rows: list) -> None:
    with open(path, "w", newline="") as fh:
        out = csv.writer(fh)
        out.writerow(["event_id", "shop", "entered_at"])
        out.writerows(rows)


def shipped() -> list:
    return events(41, date(2026, 6, 29), 42, 200_000)


if __name__ == "__main__":
    write(sys.argv[1], shipped())
