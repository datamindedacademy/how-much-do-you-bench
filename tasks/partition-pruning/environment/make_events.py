"""Make the shop event history: one folder per day, one Parquet file per hour.

Same seed, same rows, every build.

Usage: python make_events.py <events folder>
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

CLOSED = ["2026-07-21", "2026-08-15", "2026-09-27"]
DAYS = [(date(2026, 7, 1) + timedelta(days=i)).isoformat() for i in range(120)]
DAYS = [day for day in DAYS if day not in CLOSED]
ROWS = 50_000
STORES = 60
KINDS = np.array(["view", "basket", "purchase", "return"])
DEVICES = np.array(["android", "ios", "kiosk", "web"])
VERSIONS = np.array(["4.0.2", "4.1.0", "4.1.1", "4.2.0"])
CAMPAIGNS = np.array(["none", "autumn", "birthday", "newsletter", "windows"])
LANGUAGES = np.array(["nl", "fr", "de", "en"])


def write_day(events: Path, day: str, seed: int = 0) -> None:
    rng = np.random.default_rng([seed, int(day.replace("-", ""))])
    n = ROWS + int(rng.integers(-4000, 4000))
    kind = rng.choice(4, n, p=[0.7, 0.18, 0.1, 0.02])
    cents = np.where(kind >= 2, rng.integers(150, 20_000, n), 0)
    seconds = np.sort(rng.integers(0, 86_400, n))
    table = pa.table({
        "event_time": np.datetime64(day, "s") + seconds.astype("timedelta64[s]"),
        "store_id": rng.integers(1, STORES + 1, n).astype("int32"),
        "visitor_id": np.char.add("v", rng.integers(100_000, 130_000, n).astype(str)),
        "kind": KINDS[kind],
        "product": np.char.add("p-", rng.integers(1000, 5000, n).astype(str)),
        "device": DEVICES[rng.integers(0, 4, n)],
        "app_version": VERSIONS[rng.integers(0, 4, n)],
        "campaign": CAMPAIGNS[rng.integers(0, 5, n)],
        "language": LANGUAGES[rng.integers(0, 4, n)],
        "amount_cents": cents,
    })
    folder = events / f"date={day}"
    folder.mkdir(parents=True)
    edges = np.searchsorted(seconds, np.arange(25) * 3600)
    for hour in range(24):
        pq.write_table(table.slice(edges[hour], edges[hour + 1] - edges[hour]),
                       folder / f"hour-{hour:02d}.parquet", compression="zstd")


if __name__ == "__main__":
    for day in DAYS:
        write_day(Path(sys.argv[1]), day)
