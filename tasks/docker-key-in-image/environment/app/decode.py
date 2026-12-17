"""Decode the vendor's tariff file. Usage: python decode.py <in> <out>

Reads its settings from the file build.env next to this script. Writes a
description of the result next to it, as <out>.json.
"""
import hashlib
import hmac
import json
import sys
from pathlib import Path


def stream(key: bytes, size: int) -> bytes:
    blocks = (hashlib.sha256(key + i.to_bytes(8, "big")).digest() for i in range(size // 32 + 1))
    return b"".join(blocks)[:size]


def crypt(key: bytes, data: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(data, stream(key, len(data))))


if __name__ == "__main__":
    settings = dict(line.split("=", 1) for line in
                    Path(__file__).with_name("build.env").read_text().split())
    key = settings["TARIFF_KEY"].encode()
    raw = Path(sys.argv[1]).read_bytes()
    sign, body = raw[:32], raw[32:]
    if not hmac.compare_digest(sign, hmac.new(key, body, "sha256").digest()):
        sys.exit("decode: this key does not fit this file")
    text = crypt(key, body)
    Path(sys.argv[2]).write_bytes(text)
    about = {"source": sys.argv[1], "rows": text.count(b"\n") - 1, "settings": settings}
    Path(sys.argv[2] + ".json").write_text(json.dumps(about, indent=2))
