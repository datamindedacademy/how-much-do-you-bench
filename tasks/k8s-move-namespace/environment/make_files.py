"""The meter files the collector has received. Same seed, same files.

Usage: python make_files.py <directory>
"""
import sys
from datetime import date, timedelta
from pathlib import Path
from random import Random


def files() -> dict[str, str]:
    rng = Random(93)
    out = {}
    for day in range(60):
        when = date(2026, 9, 1) + timedelta(days=day)
        for vendor in ("north", "south", "coast", "harbour"):
            rows = [f"{vendor}-{rng.randrange(1000, 9999)},{rng.randrange(0, 90000) / 1000}"
                    for _ in range(rng.randrange(20, 60))]
            out[f"{when:%Y/%m}/{vendor}_{when:%d}.csv"] = "meter,kwh\n" + "\n".join(rows) + "\n"
    return out


if __name__ == "__main__":
    for name, text in files().items():
        path = Path(sys.argv[1]) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
