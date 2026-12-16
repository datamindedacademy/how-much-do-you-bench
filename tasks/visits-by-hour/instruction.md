# Visits per hour are off

Head office plans the staff of our three shops with the visits per opening
hour. Each shop opens at 09:00 and closes at 18:00, and the door sensors only
count while it is open. Yet the report shows visits at 07:00, and none after
17:00. The store managers say the afternoon rush is in the wrong place
too.

`python /app/report.py` reads `/app/door_events.csv` and writes
`/app/out/visits_by_hour.csv`. Fix the report.

- Keep the file names, the columns and their order.
- Count every event in the file once.
- Do not edit `door_events.csv`. It is replaced by a new export every few
  weeks, all year round, and the same script has to handle each one.
