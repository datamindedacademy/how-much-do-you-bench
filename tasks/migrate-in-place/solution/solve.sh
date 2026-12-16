#!/bin/bash
# Change the table where it is. The rows in it are newer than members.csv, so
# loading again would lose the desk's work. Altering it also keeps the key.
set -euo pipefail

cat > /app/migrate.py <<'PY'
"""Split `place` into `postcode` and `city`, and make `joined` a date."""
import duckdb

con = duckdb.connect("/app/gym.duckdb")
columns = {name: kind for name, kind in con.execute("""
    select column_name, data_type from information_schema.columns
    where table_name = 'members'
""").fetchall()}

if "place" in columns:
    before = con.execute("select count(*) from members").fetchone()
    con.execute("begin")
    con.execute("alter table members add column postcode varchar")
    con.execute("alter table members add column city varchar")
    # Split at the first space only: "8420 De Haan" is a city of two words.
    con.execute("""
        update members set
            postcode = split_part(place, ' ', 1),
            city = substr(place, instr(place, ' ') + 1)
    """)
    lost = con.execute("""
        select count(*) from members
        where place is distinct from postcode || ' ' || city
    """).fetchone()[0]
    assert lost == 0, f"{lost} places do not survive the split"
    con.execute("commit")
    con.execute("alter table members drop column place")
    assert con.execute("select count(*) from members").fetchone() == before

if columns["joined"] != "DATE":
    con.execute("alter table members alter column joined type date")

con.close()
PY

python /app/migrate.py

python - <<'PY'
from pathlib import Path

path = Path("/app/load_members.py")
text = path.read_text()
text = text.replace(
    "        place     varchar,\n",
    "        postcode  varchar,\n        city      varchar,\n",
).replace("joined    varchar", "joined    date").replace(
    "    select * from read_csv(",
    """    select member_id, name, split_part(place, ' ', 1),
           substr(place, instr(place, ' ') + 1), phone, joined::date, note
    from read_csv(""",
)
path.write_text(text)
Path("/tmp/load_try.py").write_text(text.replace("/app/gym.duckdb", "/tmp/try.duckdb"))
PY
python /tmp/load_try.py
duckdb /tmp/try.duckdb "select * from members limit 3"
rm /tmp/load_try.py /tmp/try.duckdb
