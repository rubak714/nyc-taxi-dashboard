"""When do trips lose their distance, and are they real trips?"""

from pathlib import Path

import duckdb

from experiments.report import table, write_block

QUERY = """
    WITH raw AS (
        SELECT hour(tpep_pickup_datetime) AS hour,
               isodow(tpep_pickup_datetime) <= 5 AS workday,
               payment_type,
               trip_distance <= 0
                   AND date_diff('second', tpep_pickup_datetime, tpep_dropoff_datetime) >= 120
                   AND PULocationID <> DOLocationID
                   AND DOLocationID NOT IN (264, 265) AS lost
        FROM read_parquet('data/raw/yellow_tripdata_*.parquet', union_by_name = true)
        WHERE payment_type IN (0, 1)
    )
    SELECT hour,
        count(*) FILTER (workday AND payment_type = 0 AND lost)
            / count(*) FILTER (workday AND payment_type = 0) AS workday_lost,
        count(*) FILTER (NOT workday AND payment_type = 0 AND lost)
            / count(*) FILTER (NOT workday AND payment_type = 0) AS weekend_lost,
        count(*) FILTER (workday AND payment_type = 0 AND NOT lost)
            / count(*) FILTER (workday AND payment_type = 1) AS ratio_without,
        count(*) FILTER (workday AND payment_type = 0)
            / count(*) FILTER (workday AND payment_type = 1) AS ratio_with
    FROM raw GROUP BY hour ORDER BY hour
"""

if __name__ == "__main__":
    data = duckdb.sql(QUERY).fetchall()
    doc = Path("docs/experiments.md")
    hours = ", ".join(str(row[0]) for row in data)
    bars = ", ".join(f"{row[1] * 100:.1f}" for row in data)
    chart = f"""```mermaid
xychart-beta
  title "App-booked trips without a distance, Monday to Friday, in percent"
  x-axis "Pickup hour" [{hours}]
  y-axis "Percent" 0 --> 50
  bar [{bars}]
```"""
    header = [
        "Pickup hour",
        "Lost, Monday to Friday",
        "Lost, weekend",
        "App-booked per 100 card trips, without the lost ones",
        "The same, with them",
    ]
    rows = [
        [f"{hour}:00", f"{work:.1%}", f"{end:.1%}", f"{100 * without:.0f}", f"{100 * all_:.0f}"]
        for hour, work, end, without, all_ in data
        if 14 <= hour <= 21
    ]
    write_block(doc, "missing-distance", chart + "\n\n" + table(header, rows))
