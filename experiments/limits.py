"""How much depends on the limits of 6 hours and 80 mph?"""

from pathlib import Path

import duckdb

from experiments.report import table, write_block

HOURS = [2, 3, 6, 12]
SPEEDS = [50, 60, 80, 100]

RAW = """
    SELECT date_diff('second', tpep_pickup_datetime, tpep_dropoff_datetime) / 3600 AS hours,
           trip_distance AS miles
    FROM read_parquet('data/raw/yellow_tripdata_*.parquet', union_by_name = true)
    WHERE trip_distance > 0 AND fare_amount > 0
"""

if __name__ == "__main__":
    counts = ", ".join(
        [f"count(*) FILTER (hours > {h})" for h in HOURS]
        + [f"count(*) FILTER (hours BETWEEN 0.0001 AND 6 AND miles / hours > {s})" for s in SPEEDS]
    )
    *found, total = duckdb.sql(f"SELECT {counts}, count(*) FROM ({RAW})").fetchall()[0]
    names = [f"longer than {h} hours" for h in HOURS] + [f"faster than {s} mph" for s in SPEEDS]
    used = {"longer than 6 hours", "faster than 80 mph"}
    rows = [
        [f"**{name}** (used)" if name in used else name, f"{n:,}", f"{n / total:.3%}"]
        for name, n in zip(names, found, strict=True)
    ]
    header = ["Remove trips that are", "Rows", "Share of trips with a fare and a distance"]
    write_block(Path("docs/experiments.md"), "limits", table(header, rows))
