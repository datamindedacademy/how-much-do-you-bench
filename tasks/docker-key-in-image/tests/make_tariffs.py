"""Make the vendor's encoded tariff file and the key that opens it.

Usage: python make_tariffs.py <app directory> <seed>
"""
import hmac
import sys
from pathlib import Path
from random import Random

REGIONS = ["coast", "harbour", "hills", "north", "south"]


def key(seed: int) -> str:
    return "tk_" + Random(seed).randbytes(18).hex()


def edition(seed: int) -> str:
    return f"2026-{seed + 3:02d}"


def rows(seed: int) -> list[tuple[str, int, int]]:
    rng = Random(seed + 1000)
    return [(rng.choice(REGIONS), hour, rng.randrange(80, 420)) for hour in range(6000)]


def write(app: Path, seed: int) -> None:
    from decode import crypt

    secret = key(seed).encode()
    text = "region,hour,cents\n" + "".join(f"{r},{h},{c}\n" for r, h, c in rows(seed))
    body = crypt(secret, text.encode())
    (app / "tariffs.enc").write_bytes(hmac.new(secret, body, "sha256").digest() + body)
    (app / "build.env").write_text(f"TARIFF_KEY={key(seed)}\nEDITION={edition(seed)}\n")


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    write(Path(sys.argv[1]), int(sys.argv[2]))
