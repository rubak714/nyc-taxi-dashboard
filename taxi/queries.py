"""Every number on the dashboard, as DuckDB SQL over the summary files."""

from dataclasses import dataclass
from pathlib import Path

import duckdb
import pandas as pd

SUMMARY = Path("data/summary")
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
# Lookup rows that are not real places: 264 "Unknown", 265 "Outside of NYC".
NOT_A_ZONE = (264, 265)


@dataclass(frozen=True)
class Filters:
    months: tuple[str, ...]
    weekdays: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7)
    borough: str | None = None

    def params(self) -> dict:
        return {
            "months": list(self.months),
            "weekdays": list(self.weekdays),
            "borough": self.borough,
        }


def connect(summary: Path = SUMMARY) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    for table in ("trips", "daily", "cleaning", "zones"):
        path = (summary / f"{table}.parquet").as_posix()
        con.execute(f"CREATE TABLE {table} AS FROM read_parquet('{path}')")
    con.execute(
        """CREATE TABLE days AS
           SELECT strftime(date, '%Y-%m') AS month, isodow(date) AS weekday,
                  count(DISTINCT date) AS days
           FROM daily GROUP BY ALL"""
    )
    return con


SELECTED = """
    WITH selected AS (
        SELECT t.*, z.zone, z.borough
        FROM trips t LEFT JOIN zones z USING (zone_id)
        WHERE t.month IN (SELECT unnest($months))
          AND t.weekday IN (SELECT unnest($weekdays))
          AND ($borough IS NULL OR z.borough = $borough)
    ),
    calendar AS (
        SELECT * FROM days
        WHERE month IN (SELECT unnest($months)) AND weekday IN (SELECT unnest($weekdays))
    )
"""


def _run(con: duckdb.DuckDBPyConnection, sql: str, filters: Filters) -> pd.DataFrame:
    return con.cursor().execute(SELECTED + sql, filters.params()).df()


def months(con: duckdb.DuckDBPyConnection) -> list[str]:
    rows = con.cursor().execute("SELECT DISTINCT month FROM days ORDER BY 1").fetchall()
    return [row[0] for row in rows]


def boroughs(con: duckdb.DuckDBPyConnection) -> list[str]:
    """Boroughs, busiest first."""
    rows = (
        con.cursor()
        .execute(
            """SELECT borough FROM trips JOIN zones USING (zone_id)
               WHERE zone_id NOT IN (SELECT unnest($skip))
               GROUP BY borough ORDER BY sum(trips) DESC""",
            {"skip": list(NOT_A_ZONE)},
        )
        .fetchall()
    )
    return [row[0] for row in rows]


def totals(con: duckdb.DuckDBPyConnection, filters: Filters) -> pd.Series:
    return _run(
        con,
        """
        SELECT coalesce(sum(trips), 0)::BIGINT AS trips,
               sum(trips) / (SELECT sum(days) FROM calendar) AS trips_per_day,
               sum(fare) / sum(fare_trips)    AS avg_fare,
               sum(miles) / sum(measured_trips) AS avg_miles,
               sum(minutes) / sum(timed_trips) AS avg_minutes,
               sum(speed_miles) / (sum(speed_minutes) / 60) AS mph,
               (sum(trips) - sum(fare_trips))::BIGINT AS no_fare,
               (sum(trips) - sum(measured_trips))::BIGINT AS no_distance,
               (sum(trips) - sum(timed_trips))::BIGINT AS no_time
        FROM selected
        """,
        filters,
    ).iloc[0]


def by_hour(con: duckdb.DuckDBPyConnection, filters: Filters) -> pd.DataFrame:
    return _run(
        con,
        """
        SELECT h.hour::INTEGER AS hour,
               coalesce(sum(trips), 0)::BIGINT AS trips,
               coalesce(sum(trips), 0) / (SELECT sum(days) FROM calendar) AS trips_per_day,
               sum(speed_miles) / (sum(speed_minutes) / 60) AS mph
        FROM range(24) h(hour) LEFT JOIN selected s ON s.hour = h.hour
        GROUP BY h.hour ORDER BY h.hour
        """,
        filters,
    )


def by_weekday_hour(con: duckdb.DuckDBPyConnection, filters: Filters) -> pd.DataFrame:
    """Average trips in each hour of each weekday (total / number of such days)."""
    return _run(
        con,
        """
        , counts AS (SELECT weekday, hour, sum(trips) AS trips FROM selected GROUP BY ALL),
        n AS (SELECT weekday, sum(days) AS days FROM calendar GROUP BY weekday)
        SELECT n.weekday::INTEGER AS weekday, h.hour::INTEGER AS hour,
               coalesce(c.trips, 0) / n.days AS trips_per_day
        FROM n CROSS JOIN range(24) h(hour)
        LEFT JOIN counts c ON c.weekday = n.weekday AND c.hour = h.hour
        ORDER BY ALL
        """,
        filters,
    )


def by_month(con: duckdb.DuckDBPyConnection, filters: Filters) -> pd.DataFrame:
    """Trips per day, so 28-day February compares fairly with 31-day months."""
    return _run(
        con,
        """
        , n AS (SELECT month, sum(days) AS days FROM calendar GROUP BY month)
        SELECT n.month,
               coalesce(sum(s.trips), 0)::BIGINT AS trips,
               coalesce(sum(s.trips), 0) / n.days AS trips_per_day,
               sum(s.fare) / sum(s.fare_trips) AS avg_fare,
               sum(s.speed_miles) / (sum(s.speed_minutes) / 60) AS mph
        FROM n LEFT JOIN selected s ON s.month = n.month
        GROUP BY n.month, n.days ORDER BY n.month
        """,
        filters,
    )


def by_date(con: duckdb.DuckDBPyConnection, filters: Filters) -> pd.DataFrame:
    return (
        con.cursor()
        .execute(
            """
            SELECT date, coalesce(sum(trips) FILTER ($borough IS NULL OR borough = $borough), 0)
                       ::BIGINT AS trips
            FROM daily
            WHERE strftime(date, '%Y-%m') IN (SELECT unnest($months))
              AND isodow(date) IN (SELECT unnest($weekdays))
            GROUP BY date ORDER BY date
            """,
            filters.params(),
        )
        .df()
    )


def by_zone(con: duckdb.DuckDBPyConnection, filters: Filters) -> pd.DataFrame:
    # `share` is of all selected trips, including the ones with no usable zone.
    return _run(
        con,
        f"""
        , ranked AS (
            SELECT zone_id, zone, borough, sum(trips)::BIGINT AS trips,
                   sum(trips) / (SELECT sum(trips) FROM selected) AS share
            FROM selected GROUP BY ALL
        )
        SELECT zone_id, zone, borough, trips,
               trips / (SELECT sum(days) FROM calendar) AS trips_per_day, share
        FROM ranked
        WHERE zone IS NOT NULL AND zone_id NOT IN {NOT_A_ZONE}
        ORDER BY trips DESC, zone
        """,
        filters,
    )


def cleaning_report(con: duckdb.DuckDBPyConnection, selected: tuple[str, ...]) -> pd.DataFrame:
    return (
        con.cursor()
        .execute(
            """
            SELECT outcome, sum(trips)::BIGINT AS trips,
                   sum(trips) / sum(sum(trips)) OVER () AS share
            FROM cleaning WHERE month IN (SELECT unnest($months))
            GROUP BY outcome ORDER BY trips DESC
            """,
            {"months": list(selected)},
        )
        .df()
    )


def reconcile_months(con: duckdb.DuckDBPyConnection, selected: tuple[str, ...]) -> pd.DataFrame:
    """Compare independently aggregated counts before any day or borough filters."""
    return (
        con.cursor()
        .execute(
            """
        WITH kept AS (
            SELECT month, sum(trips) AS n FROM cleaning WHERE outcome = 'Kept' GROUP BY month
        ), dashboard AS (
            SELECT month, sum(trips) AS n FROM trips GROUP BY month
        )
        SELECT month, coalesce(kept.n, 0)::BIGINT AS kept_trips,
               coalesce(dashboard.n, 0)::BIGINT AS dashboard_trips,
               kept_trips - dashboard_trips AS difference
        FROM (SELECT DISTINCT unnest($months) AS month)
        LEFT JOIN kept USING (month)
        LEFT JOIN dashboard USING (month)
        ORDER BY month
        """,
            {"months": list(selected)},
        )
        .df()
    )
