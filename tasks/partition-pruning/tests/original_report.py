"""Write a summary per store for one day.

Usage: python /app/daily_report.py --date 2026-10-14
"""
import argparse
from pathlib import Path

import pandas as pd

EVENTS = Path("/app/events")
OUT = Path("/app/out")


def load_events() -> pd.DataFrame:
    frames = []
    for path in sorted(EVENTS.glob("date=*/*.parquet")):
        frame = pd.read_parquet(path)
        frame["date"] = path.parent.name.removeprefix("date=")
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    day = parser.parse_args().date

    events = load_events()
    events = events[events["date"] == day]
    purchases = events[events["kind"] == "purchase"]

    by_store = events.groupby("store_id")
    report = pd.DataFrame({
        "events": by_store.size(),
        "visitors": by_store["visitor_id"].nunique(),
        "purchases": purchases.groupby("store_id").size(),
        "revenue_cents": purchases.groupby("store_id")["amount_cents"].sum(),
    }).fillna(0).astype("int64")

    OUT.mkdir(exist_ok=True)
    report.sort_index().to_csv(OUT / f"report_{day}.csv", index_label="store_id")


if __name__ == "__main__":
    main()
