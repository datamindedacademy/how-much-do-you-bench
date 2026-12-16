# Last year's revenue keeps moving

`bash /app/run_report.sh` runs `/app/report.sql` on `/app/shop.duckdb` and writes
units and revenue per month to `/app/out/revenue_by_month.csv`.

Finance closed 2025 months ago. Still, every time we change a price in
`price_list`, the revenue of those old months changes too. An order must count
at the price the customer paid on the day of the order (`order_date`).

A price applies from the start of its `valid_from` day until the next price of
that product starts. Every order line counts exactly once.

Fix `/app/report.sql`. Change nothing else: not the database, not
`run_report.sh`. Keep the columns `month` (like `2025-05`), `units` and
`revenue`, with one row per month, oldest first. Revenue must be right to the
cent.

We run the same report on the database of our other shop, so it has to work
there too.
