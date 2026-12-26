"""Does a negative fare mean that a trip was cancelled?"""

from pathlib import Path

import duckdb

from experiments.report import table, write_block

# A refund repeats its trip: same vendor, start time and zones, but with a positive fare.
QUERY = """
    WITH raw AS (
        SELECT VendorID AS vendor, tpep_pickup_datetime AS pickup, PULocationID AS origin,
               DOLocationID AS destination, fare_amount AS fare, payment_type = 0 AS flex
        FROM read_parquet('data/raw/yellow_tripdata_*.parquet', union_by_name = true)
    ),
    paid AS (SELECT DISTINCT vendor, pickup, origin, destination FROM raw WHERE fare > 0)
    SELECT flex, count(*) AS negative, count(paid.pickup) AS repeats
    FROM raw LEFT JOIN paid USING (vendor, pickup, origin, destination)
    WHERE fare < 0
    GROUP BY flex ORDER BY flex
"""

if __name__ == "__main__":
    rows = [
        [
            "App-booked flex fare" if flex else "All other trips",
            f"{negative:,}",
            f"{repeats:,}",
            f"{repeats / negative:.1%}",
        ]
        for flex, negative, repeats in duckdb.sql(QUERY).fetchall()
    ]
    header = ["Trips with a negative fare", "Rows", "With a matching paid trip", "Share"]
    write_block(Path("docs/experiments.md"), "refunds", table(header, rows))
