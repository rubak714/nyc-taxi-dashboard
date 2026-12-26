"""What would the usual one-line filter have done to the result?"""

from pathlib import Path

import duckdb

from experiments.report import table, write_block
from taxi.build import RAW, trips_sql

NAIVE = "raw_fare > 0 AND raw_miles > 0 AND raw_minutes > 0 AND raw_minutes <= 360"

if __name__ == "__main__":
    con = duckdb.connect()
    con.execute(f"CREATE VIEW trips AS {trips_sql(RAW)}")
    con.execute(
        f"""CREATE TABLE cube AS
            SELECT month(pickup) AS month, hour(pickup) AS hour, isodow(pickup) <= 5 AS workday,
                   count(*) FILTER (problem IS NULL) AS used,
                   count(*) FILTER (problem IS NULL AND {NAIVE}) AS naive
            FROM trips GROUP BY ALL"""
    )
    rows = []
    for label, condition in [
        ("All of 2025", "true"),
        ("November", "month = 11"),
        ("December", "month = 12"),
        ("Monday to Friday, 4 pm to 8 pm", "workday AND hour BETWEEN 16 AND 19"),
        ("Monday to Friday, all other hours", "workday AND hour NOT BETWEEN 16 AND 19"),
    ]:
        used, naive = con.execute(
            f"SELECT sum(used), sum(naive) FROM cube WHERE {condition}"
        ).fetchone()
        rows.append([label, f"{used:,}", f"{naive:,}", f"{1 - naive / used:.1%}"])

    november, december = con.execute(
        """SELECT sum(used) / IF(month = 11, 30, 31), sum(naive) / IF(month = 11, 30, 31)
           FROM cube WHERE month >= 11 GROUP BY month ORDER BY month"""
    ).fetchall()
    used, naive = (after / before - 1 for before, after in zip(november, december, strict=True))
    header = ["Period", "Trips kept here", "Trips the one-line filter keeps", "Lost"]
    text = table(header, rows) + (
        f"\n\nTrips per day from November to December: **{used:+.1%}** with the rules used here, "
        f"**{naive:+.1%}** with the one-line filter."
    )
    write_block(Path("docs/experiments.md"), "naive-filter", text)
