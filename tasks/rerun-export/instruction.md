# The invoice export for the accountant

This command writes the invoices of one month to
`/app/exports/invoices_2026-03.csv`, from `/app/invoices.duckdb`:

```
python /app/export_month.py 2026-03
```

The accountant's program looks in `/app/exports` every few minutes and loads
each `.csv` file that is new or changed. The accountant found two wrong files:

- **March 2026.** The export crashed halfway, because the disk was full. The
  accountant got half a month. We ran it again, and now many invoices are in the
  file twice.
- **February 2026.** We only exported this month in April. The file holds
  April's invoices.

Fix `/app/export_month.py`. Whichever month we ask for, on whatever day and
however often, its file must hold exactly the invoices of that month, each one
once.

Then export February and March 2026 again.

Keep the command, file names, columns, header and the order of the invoices.
Do not change the database.
