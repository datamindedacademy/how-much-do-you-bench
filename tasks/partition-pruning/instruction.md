# The daily store report takes too long

Every morning we run:

```
python /app/daily_report.py --date 2026-10-14
```

It writes a summary per store for that day to `/app/out/report_2026-10-14.csv`.
The numbers are right. But the job gets slower every week, and the stores now
open before it is done.

Make `/app/daily_report.py` at least eight times faster than it is now, for any
date. We will time the old and the new script one after the other on the same
machine.

The command, the output file and everything in it must stay the same: columns,
rows, order and values. The job also runs on days when the stores are closed.

Change nothing in `/app/events`. Other teams write to it and correct old days,
so every run must work from the events as they are at that moment. Do not keep
results or copies of the data between runs.
