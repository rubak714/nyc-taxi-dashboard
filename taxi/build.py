"""Clean the raw trips with DuckDB and write the small summary files the dashboard reads.

DuckDB queries the Parquet files in place, so the trips are never loaded into Python.
"""

import time
from pathlib import Path

import duckdb

RAW = Path("data/raw")
SUMMARY = Path("data/summary")

# Rows that are not usable trips. Checked in order: a row is counted under the first
# rule it breaks, so raw rows = kept rows + every rule's rows. IS NOT TRUE makes a
# missing value fail the check instead of slipping through.
RULES: list[tuple[str, str]] = [
    ("Pickup outside the file's month", "(date_trunc('month', pickup) = file_month) IS NOT TRUE"),
    # Meter corrections: about 9 in 10 repeat an existing trip with the sign flipped.
    # Payment type 0 (app-booked "flex fare") is exempt, see KNOWN_FARE.
    ("Refund or correction entry", "raw_fare < 0 AND payment_type <> 0"),
    ("Drop-off before pickup", "(dropoff >= pickup) IS NOT TRUE"),
    ("Longer than 6 hours", "raw_minutes > 360"),
    # Without a distance, two zones and a plausible duration still prove that the taxi drove.
    (
        "No distance and no sign of a trip",
        "(raw_miles > 0) IS NOT TRUE AND (raw_minutes >= 2 AND zone_id <> dropoff_zone_id "
        "AND dropoff_zone_id NOT IN (264, 265)) IS NOT TRUE",
    ),
    ("Average speed above 80 mph", "raw_minutes > 0 AND raw_miles / (raw_minutes / 60) > 80"),
]

# Some real trips have one unusable field. Dropping them would undercount pickups
# (and fake a jump in December 2025, when TLC's negative flex fares stop), so the trip
# is kept and only the bad field is ignored in averages:
# - flex-fare trips: about one in six has a negative fare until November, then the field
#   changes its meaning and the average jumps from $16 to $28. No flex fare is averaged.
# - about 946,000 trips, mostly flex fare, with a duration and two zones but no distance
# - vendor 7, which reports every drop-off time as equal to the pickup time
#
# DECIMAL, because the sum of many floating point numbers depends on their order, and
# DuckDB adds them up on several cores in a new order every time.
KNOWN_FARE = (
    "CASE WHEN raw_fare > 0 AND raw_fare <= 1000 AND payment_type <> 0 "
    "THEN raw_fare::DECIMAL(12, 2) END"
)
KNOWN_MILES = "CASE WHEN raw_miles > 0 THEN raw_miles::DECIMAL(12, 2) END"
KNOWN_MINUTES = "CASE WHEN raw_minutes > 0 THEN raw_minutes::DECIMAL(12, 4) END"


def trips_sql(raw: Path) -> str:
    """One row per raw trip, with `problem` naming the first broken rule (NULL = keep)."""
    cases = "\n".join(
        f"            WHEN {test} THEN '{name.replace(chr(39), chr(39) * 2)}'"
        for name, test in RULES
    )
    files = (raw / "yellow_tripdata_*.parquet").as_posix()
    return f"""
    WITH source AS (
        SELECT
            tpep_pickup_datetime  AS pickup,
            tpep_dropoff_datetime AS dropoff,
            date_diff('second', tpep_pickup_datetime, tpep_dropoff_datetime) / 60.0
                AS raw_minutes,
            trip_distance AS raw_miles,
            fare_amount   AS raw_fare,
            payment_type,
            PULocationID  AS zone_id,
            DOLocationID  AS dropoff_zone_id,
            strptime(
                regexp_extract(filename, '(\\d{{4}}-\\d{{2}})\\.parquet$', 1) || '-01', '%Y-%m-%d'
            ) AS file_month
        FROM read_parquet('{files}', filename = true, union_by_name = true)
    )
    SELECT *,
        {KNOWN_FARE} AS fare,
        {KNOWN_MILES} AS miles,
        {KNOWN_MINUTES} AS minutes,
        CASE
{cases}
        END AS problem
    FROM source
    """


def build(raw: Path = RAW, out: Path = SUMMARY) -> dict[str, int]:
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"CREATE VIEW trips AS {trips_sql(raw)}")

    def write(name: str, query: str) -> None:
        target = (out / name).as_posix()
        con.execute(f"COPY ({query}) TO '{target}' (FORMAT parquet, COMPRESSION zstd)")

    zones = (raw / "taxi_zone_lookup.csv").as_posix()
    write(
        "zones.parquet",
        f"""
        SELECT LocationID::SMALLINT AS zone_id, Borough AS borough, Zone AS zone
        FROM read_csv('{zones}', header = true, nullstr = '')
        ORDER BY zone_id
        """,
    )
    # Trips and totals per month x weekday x hour x zone. Totals, not averages, so
    # any filter can re-aggregate them correctly. Whole dollars, miles and minutes
    # keep the file small. isodow: 1 = Monday.
    write(
        "trips.parquet",
        """
        SELECT
            strftime(file_month, '%Y-%m')   AS month,
            isodow(pickup)::TINYINT         AS weekday,
            hour(pickup)::TINYINT           AS hour,
            zone_id::SMALLINT               AS zone_id,
            count(*)::INTEGER               AS trips,
            count(fare)::INTEGER            AS fare_trips,
            round(sum(fare))::INTEGER       AS fare,
            count(miles)::INTEGER           AS measured_trips,
            round(sum(miles))::INTEGER      AS miles,
            count(minutes)::INTEGER         AS timed_trips,
            round(sum(minutes))::INTEGER    AS minutes,
            -- Speed needs both, so it gets its own totals.
            round(sum(miles) FILTER (minutes IS NOT NULL))::INTEGER AS speed_miles,
            round(sum(minutes) FILTER (miles IS NOT NULL))::INTEGER AS speed_minutes
        FROM trips
        WHERE problem IS NULL
        GROUP BY ALL
        ORDER BY month, zone_id, weekday, hour
        """,
    )
    # Trips per date and borough: shows holidays, and says how many Mondays,
    # Tuesdays... each month has, which is needed for trips *per day*.
    write(
        "daily.parquet",
        f"""
        SELECT pickup::DATE AS date, borough, count(*)::INTEGER AS trips
        FROM trips LEFT JOIN '{(out / "zones.parquet").as_posix()}' USING (zone_id)
        WHERE problem IS NULL
        GROUP BY ALL
        ORDER BY ALL
        """,
    )
    write(
        "cleaning.parquet",
        """
        SELECT strftime(file_month, '%Y-%m') AS month,
               coalesce(problem, 'Kept') AS outcome,
               count(*) AS trips
        FROM trips
        GROUP BY ALL
        ORDER BY ALL
        """,
    )
    report = con.execute(
        f"""SELECT outcome, sum(trips)::BIGINT FROM '{(out / "cleaning.parquet").as_posix()}'
            GROUP BY outcome ORDER BY 2 DESC"""
    ).fetchall()
    return dict(report)


def main() -> None:
    start = time.perf_counter()
    report = build()
    total = sum(report.values())
    print(f"{total:,} raw rows cleaned and summarised in {time.perf_counter() - start:.1f}s")
    for outcome, trips in report.items():
        print(f"  {trips:>12,}  {trips / total:7.3%}  {outcome}")


if __name__ == "__main__":
    main()
