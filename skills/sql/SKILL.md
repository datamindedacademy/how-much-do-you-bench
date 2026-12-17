---
name: sql
description: Use before you change any query, .sql file, dbt model, or script that reads or writes a database (DuckDB, Postgres), also when the SQL is inside Python. Wrong SQL runs without an error and its output looks normal; this skill has the checks that find it.
---

# SQL

Wrong SQL usually runs, and its output looks normal. Only a comparison shows the
mistake. Do these steps in order. Each check is a command you run, not something
you reason about.

## 1. List what must be true

Before you edit, write a numbered list with one line for each:

- rule in the task, and rule in the files: comments, docs, and the descriptions
  of tables as well as of columns
- complaint in the task, also one that is mentioned in passing, such as a crash
- thing that must not change

You check every line in step 5. A line without a check is where you will fail.

## 2. Protect the data

Read a script before you run it. `DROP`, `DELETE`, `CREATE OR REPLACE` or a reload
from a file destroys rows that exist nowhere else. Make a copy first, and try every
script that writes on a copy, never on the real database:

```bash
cp /app/x.duckdb /tmp/before.duckdb; cp /app/x.duckdb /tmp/try.duckdb
sed 's#/app/x.duckdb#/tmp/try.duckdb#g' /app/load.py > /tmp/load_try.py && python /tmp/load_try.py
```

Run on the real database only what the task asks you to run.

## 3. Test what you assume, on the whole table

A `LIMIT 20` or one example proves nothing.

- **NULLs:** count them in every column you join, filter or compare on.
  `a != b` skips rows with a NULL. Use `a IS DISTINCT FROM b`.
- **Keys:** look for duplicates with `GROUP BY key HAVING count(*) > 1`.
- **Ranges:** look for gaps and overlaps per key.
- When a column seems to say the same as a rule in the task, count the rows where
  they disagree. If any do, follow the rule.

## 4. Compare before and after

A query: rows and totals must survive the joins. More rows means that some matched
twice, fewer means that some matched nothing.

```sql
SELECT (SELECT count(*) FROM orders) AS source_rows,
       (SELECT count(*) FROM orders o JOIN ... ON ...) AS joined_rows,
       (SELECT sum(quantity) FROM orders) AS source_total,
       (SELECT sum(quantity) FROM orders o JOIN ... ON ...) AS joined_total;
```

A changed table: compare the real database with your copy, in both directions.
Both counts must be 0 for the columns that should stay the same.

```bash
duckdb /tmp/before.duckdb "ATTACH '/app/x.duckdb' AS now (READ_ONLY);
SELECT (SELECT count(*) FROM (SELECT id, a FROM t EXCEPT ALL SELECT id, a FROM now.t)) AS lost,
       (SELECT count(*) FROM (SELECT id, a FROM now.t EXCEPT ALL SELECT id, a FROM t)) AS added;"
```

Then try the bad case, on a copy:

- A test or constraint: break the data once for each rule, and see it fail each time.
- A script that writes a file: it can stop halfway. Write to a temporary name that
  no reader picks up, then rename it with `os.replace`.
- A script that runs more than once: run it twice and compare.

## 5. Finish with the list

Run the task's own command. Your last message is the list from step 1 with, for
each line, the check you ran on the final version and the number it gave. If a line
has no check, you are not finished.
