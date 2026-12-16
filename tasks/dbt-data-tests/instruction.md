# Tests for the shop project

`/app/shop` is a small dbt project on DuckDB. Every night new files replace
those in `/app/shop/raw`, and then `dbt build` runs in `/app/shop`.

Last month one customer was in the file twice. The build was green, and the
revenue dashboard counted that customer's orders double for a week.

The project has no tests. `models/schema.yml` describes what must be true of
the data. Add tests, so that `dbt build` fails when the data breaks one of those
rules, and passes as long as it does not.

- Today's files are fine.
- The models keep returning what they return now.
- Use the dbt that is installed, without extra packages.
