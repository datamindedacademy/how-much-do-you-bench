# New shape for the members table

The gym keeps its members in the table `members` in `/app/gym.duckdb`. The
front desk works in it every day.

Change the table:

- `place` ("9000 Gent") becomes two text columns, `postcode` and `city`.
- `joined` becomes a `DATE`.

Nothing else about the table may change, and nothing in it may get lost.

Put the migration in `/app/migrate.py` and run it. A second run must change
nothing.

Give `/app/load_members.py` the new shape too. Our second gym will use it to
load its own `members.csv`.
