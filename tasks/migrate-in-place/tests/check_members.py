"""Compare the members table with what the desk had in it.

Checked three times: as the agent left it, after one more run of migrate.py,
and after migrate.py ran on a new copy of the original table. Then the load
script fills an empty database, which must give the sign-up list in the new
shape.
"""
import subprocess
import sys
from datetime import date
from pathlib import Path

import duckdb

sys.path.insert(0, "/tests")
from make_gym import FIELDS, after_desk, signups  # noqa: E402

DB = Path("/app/gym.duckdb")
TYPES = {"member_id": "INTEGER", "name": "VARCHAR", "postcode": "VARCHAR",
         "city": "VARCHAR", "phone": "VARCHAR", "joined": "DATE", "note": "VARCHAR"}


def new_shape(rows: list) -> dict:
    out = {}
    for row in rows:
        rec = dict(zip(FIELDS, row))
        rec["postcode"], rec["city"] = rec.pop("place").split(" ", 1)
        rec["joined"] = date.fromisoformat(rec["joined"])
        rec["note"] = rec["note"] or None
        out[rec["member_id"]] = rec
    return out


DESK = new_shape(after_desk())
SIGNUPS = new_shape(signups())

failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f": {detail}"))
    failures += not ok


def check_table(when: str, expected: dict = DESK) -> None:
    try:
        con = duckdb.connect(str(DB), read_only=True)
        info = con.execute("pragma table_info('members')").fetchall()
        rows = con.execute(f"select {', '.join(TYPES)} from members").fetchall()
        con.close()
    except duckdb.Error as exc:
        check(f"{when}: the new columns are there", False, str(exc).splitlines()[0])
        return
    kinds = {name: kind for _, name, kind, *_ in info}
    check(f"{when}: columns and types", kinds == TYPES, f"got {kinds}")
    check(f"{when}: member_id is still the primary key",
          [name for _, name, *_, pk in info if pk] == ["member_id"], "no key")
    check(f"{when}: name is still not null",
          any(name == "name" and notnull for _, name, _, notnull, *_ in info),
          "name accepts null")

    got = {r[0]: dict(zip(TYPES, r)) for r in rows}
    check(f"{when}: one row per member", len(got) == len(rows),
          f"{len(rows)} rows, {len(got)} members")
    check(f"{when}: no member lost", not expected.keys() - got.keys(),
          f"{len(expected.keys() - got.keys())} missing")
    check(f"{when}: no member came back", not got.keys() - expected.keys(),
          f"{len(got.keys() - expected.keys())} rows that should not be there")
    wrong = [(k, c) for k in got.keys() & expected.keys() for c in TYPES
             if got[k][c] != expected[k][c]]
    example = ""
    if wrong:
        k, c = min(wrong)
        example = (f"{len(wrong)} wrong, such as {c} of member {k}: "
                   f"{got[k][c]!r}, expected {expected[k][c]!r}")
    check(f"{when}: every value kept", not wrong, example)


def run_script(when: str, name: str) -> None:
    run = subprocess.run([sys.executable, f"/app/{name}"], cwd="/app",
                         capture_output=True, text=True, timeout=60)
    check(f"{when}: {name} runs", run.returncode == 0, run.stderr[-600:])


check_table("as left")

run_script("second run", "migrate.py")
check_table("second run")

left = DB.with_suffix(".left") if DB.exists() else None
if left:
    DB.rename(left)
con = duckdb.connect(str(DB))
con.execute("""create table members (member_id integer primary key,
    name varchar not null, place varchar, phone varchar, joined varchar, note varchar)""")
con.executemany("insert into members values (?, ?, ?, ?, ?, ?)", after_desk())
con.close()
run_script("on a new copy", "migrate.py")
check_table("on a new copy")

DB.unlink(missing_ok=True)
run_script("second gym", "load_members.py")
check_table("second gym", SIGNUPS)

# Put the agent's own database back, for whoever looks at the artifacts.
if left:
    left.replace(DB)

sys.exit(1 if failures else 0)
