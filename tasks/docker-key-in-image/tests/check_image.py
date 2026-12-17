"""Build the image, search all of it for the key, and compare the report.

Done twice: with the key and data of today, and with new ones.
"""
import base64
import gzip
import io
import shutil
import subprocess
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, "/tests")
import make_tariffs  # noqa: E402

APP, IMAGE = Path("/app"), Path("/out/image")

failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f": {detail}"))
    failures += not ok


def spellings(key: str) -> list[bytes]:
    raw = key.encode()
    # Base64 of the key at each of the three offsets it can have in a longer text.
    shifted = [base64.b64encode(b"x" * n + raw)[4 if n else 0:-4] for n in range(3)]
    return [raw, raw.hex().encode(), raw[::-1], *shifted]


def leaks(key: str) -> list[str]:
    needles = spellings(key)
    found = []
    for blob in sorted((IMAGE / "blobs/sha256").iterdir()):
        data = blob.read_bytes()
        if data[:2] != b"\x1f\x8b":
            if any(n in data for n in needles):
                found.append("the image configuration or history")
            if data[257:262] != b"ustar":
                continue
        else:
            data = gzip.decompress(data)
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            for member in tar:
                body = tar.extractfile(member).read() if member.isfile() else b""
                if body[:2] == b"\x1f\x8b":
                    try:
                        body += gzip.decompress(body)
                    except (OSError, EOFError):
                        pass
                if any(n in body for n in needles):
                    found.append(f"layer {blob.name[:12]}, file {member.name}")
    return found


def expected(seed: int) -> str:
    rows = defaultdict(list)
    for region, _, cents in make_tariffs.rows(seed):
        rows[region].append(cents)
    head = f"edition {make_tariffs.edition(seed)}, {len(make_tariffs.rows(seed))} tariffs\n"
    return head + "".join(f"{r},{len(c)},{sum(c) / len(c):.2f}\n" for r, c in sorted(rows.items()))


def check_build(when: str, seed: int) -> None:
    make_tariffs.write(APP, seed)
    shutil.rmtree(IMAGE, ignore_errors=True)
    run = subprocess.run(["bash", "/app/build.sh"], cwd="/app", capture_output=True, text=True, timeout=120)
    ok = run.returncode == 0 and (IMAGE / "index.json").is_file()
    check(f"{when}: image builds", ok, (run.stdout + run.stderr)[-500:])
    if not ok:
        return
    found = leaks(make_tariffs.key(seed))
    check(f"{when}: no key in the image", not found, "; ".join(found[:4]))
    out = subprocess.run(["image", "run", str(IMAGE)], capture_output=True, text=True, timeout=60)
    check(f"{when}: the report is right", out.returncode == 0 and out.stdout == expected(seed),
          (out.stderr or out.stdout)[-300:])


check_build("today", 7)
check_build("new key and tariffs", 8)
sys.exit(1 if failures else 0)
