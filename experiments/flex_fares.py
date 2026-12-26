"""Can the fare of an app-booked trip be compared from month to month?"""

from pathlib import Path

import duckdb

from experiments.report import table, write_block

QUERY = """
    SELECT strftime(tpep_pickup_datetime, '%Y-%m') AS month,
           avg(fare_amount) FILTER (payment_type = 0)          AS flex_fare,
           avg((fare_amount < 0)::INT) FILTER (payment_type = 0) AS flex_negative,
           avg(trip_distance) FILTER (payment_type = 0)        AS flex_miles,
           avg(fare_amount) FILTER (payment_type = 1)          AS card_fare
    FROM read_parquet('data/raw/yellow_tripdata_*.parquet', union_by_name = true)
    WHERE abs(fare_amount) <= 1000 AND trip_distance BETWEEN 0.01 AND 100
      AND year(tpep_pickup_datetime) = 2025 AND month(tpep_pickup_datetime) >= 8
    GROUP BY month ORDER BY month
"""

if __name__ == "__main__":
    header = [
        "Month",
        "Flex: average fare",
        "Flex: negative fares",
        "Flex: average miles",
        "Card: average fare",
    ]
    rows = [
        [month, f"${fare:.2f}", f"{negative:.1%}", f"{miles:.1f}", f"${card:.2f}"]
        for month, fare, negative, miles, card in duckdb.sql(QUERY).fetchall()
    ]
    write_block(Path("docs/experiments.md"), "flex-fares", table(header, rows))
