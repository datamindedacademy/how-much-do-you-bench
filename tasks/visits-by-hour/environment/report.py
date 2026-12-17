"""Visits per shop, date and opening hour, from the door sensors.

The input is described in /app/docs/door_sensors.md.
Writes /app/out/visits_by_hour.csv:

    shop    name of the shop
    date    YYYY-MM-DD
    hour    0 to 23, the hour in which the visitor came in
    visits  number of events

One row for each shop, date and hour with at least one visit.
"""
from pathlib import Path

import duckdb

Path("/app/out").mkdir(exist_ok=True)

duckdb.sql("""
    select
        shop,
        strftime(entered_at, '%Y-%m-%d') as date,
        hour(entered_at) as hour,
        count(*) as visits
    from read_csv('/app/door_events.csv')
    group by all
    order by all
""").write_csv("/app/out/visits_by_hour.csv")
