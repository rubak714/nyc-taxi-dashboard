"""Runs the real build on a handful of made-up trips whose right answers are known by hand."""

from pathlib import Path

import duckdb
import pytest
from streamlit.testing.v1 import AppTest

from taxi import queries
from taxi.build import RULES, build
from taxi.queries import Filters

JAN, FEB = "2025-01", "2025-02"

# pickup, dropoff, miles, fare, zone, payment type. All trips end in zone 1.
JANUARY = [
    ("2025-01-06 08:00", "2025-01-06 08:10", 2.0, 10.0, 1, 1),  # Monday
    ("2025-01-06 08:30", "2025-01-06 08:40", 4.0, 20.0, 1, 1),  # Monday
    ("2025-01-13 08:00", "2025-01-13 08:10", 2.0, 10.0, 2, 1),  # Monday
    ("2025-01-11 23:55", "2025-01-12 00:05", 1.0, 12.0, 2, 1),  # Saturday, ends Sunday
    ("2025-01-13 09:00", "2025-01-13 09:10", 1.0, 10.0, 264, 1),  # Monday, unknown zone
    # One row per cleaning rule, in the order of RULES
    ("2024-12-31 23:59", "2025-01-01 00:10", 2.0, 10.0, 1, 1),
    ("2025-01-07 08:00", "2025-01-07 08:10", 2.0, -10.0, 1, 2),
    ("2025-01-07 08:00", "2025-01-07 07:59", 2.0, 10.0, 1, 1),
    ("2025-01-07 08:00", "2025-01-07 14:01", 2.0, 10.0, 1, 1),
    ("2025-01-07 08:00", "2025-01-07 08:10", 0.0, 10.0, 1, 1),
    ("2025-01-07 08:00", "2025-01-07 08:10", 50.0, 10.0, 1, 1),
    # Breaks two rules: counted once, under the first
    ("2025-01-07 08:00", "2025-01-07 08:10", 0.0, -10.0, 1, 2),
]
FEBRUARY = [("2025-02-03 08:00", "2025-02-03 08:10", 2.0, 10.0, 1, 1)]


def write_month(path: Path, rows) -> None:
    con = duckdb.connect()
    con.execute(
        """CREATE TABLE t (tpep_pickup_datetime TIMESTAMP, tpep_dropoff_datetime TIMESTAMP,
           trip_distance DOUBLE, fare_amount DOUBLE, PULocationID INTEGER,
           payment_type BIGINT, DOLocationID INTEGER DEFAULT 1)"""
    )
    con.executemany("INSERT INTO t VALUES (?, ?, ?, ?, ?, ?, DEFAULT)", rows)
    con.execute(f"COPY t TO '{path.as_posix()}' (FORMAT parquet)")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    raw, out = tmp_path_factory.mktemp("raw"), tmp_path_factory.mktemp("summary")
    write_month(raw / f"yellow_tripdata_{JAN}.parquet", JANUARY)
    write_month(raw / f"yellow_tripdata_{FEB}.parquet", FEBRUARY)
    (raw / "taxi_zone_lookup.csv").write_text(
        '"LocationID","Borough","Zone","service_zone"\n'
        '1,"Manhattan","Midtown","Yellow Zone"\n'
        '2,"Queens","JFK Airport","Airports"\n'
        '264,"Unknown","N/A","N/A"\n'
    )
    return build(raw, out), queries.connect(out)


def test_each_bad_row_is_counted_once_under_its_first_rule(built):
    report, _ = built
    names = [name for name, _ in RULES]
    expected = dict.fromkeys(names, 1) | {"Kept": 6, "Refund or correction entry": 2}
    assert report == expected
    assert sum(report.values()) == len(JANUARY) + len(FEBRUARY)


ZONES_CSV = "LocationID,Borough,Zone,service_zone\n1,Manhattan,Midtown,Y\n"


def test_missing_values_are_removed_not_kept(tmp_path):
    write_month(
        tmp_path / f"yellow_tripdata_{JAN}.parquet",
        [
            ("2025-01-06 08:00", "2025-01-06 08:10", None, 10.0, 1, 1),
            ("2025-01-06 08:00", None, 2.0, 10.0, 1, 1),
        ],
    )
    (tmp_path / "taxi_zone_lookup.csv").write_text(ZONES_CSV)
    assert "Kept" not in build(tmp_path, tmp_path / "out")


def test_a_trip_without_distance_is_kept_only_if_it_clearly_drove(tmp_path):
    write_month(
        tmp_path / f"yellow_tripdata_{JAN}.parquet",
        [
            ("2025-01-06 08:00", "2025-01-06 08:20", 0.0, 10.0, 2, 0),  # other zone, 20 minutes
            ("2025-01-06 08:00", "2025-01-06 08:20", 0.0, 10.0, 1, 0),  # ends where it began
            ("2025-01-06 08:00", "2025-01-06 08:01", 0.0, 10.0, 2, 0),  # over after a minute
        ],
    )
    (tmp_path / "taxi_zone_lookup.csv").write_text(ZONES_CSV)
    report = build(tmp_path, tmp_path / "out")
    assert report == {"Kept": 1, "No distance and no sign of a trip": 2}


def test_real_trips_with_one_bad_field_count_but_do_not_skew_averages(tmp_path):
    write_month(
        tmp_path / f"yellow_tripdata_{JAN}.parquet",
        [
            ("2025-01-06 08:00", "2025-01-06 08:10", 2.0, 10.0, 1, 1),
            ("2025-01-06 08:00", "2025-01-06 08:10", 2.0, -4.0, 1, 0),  # flex, bad fare
            ("2025-01-06 08:00", "2025-01-06 08:10", 2.0, 99.0, 1, 0),  # flex, unreliable fare
            ("2025-01-06 08:00", "2025-01-06 08:10", 2.0, 863372.12, 1, 1),  # typo fare
            ("2025-01-06 08:00", "2025-01-06 08:00", 9.0, 10.0, 1, 1),  # no drop-off time
        ],
    )
    (tmp_path / "taxi_zone_lookup.csv").write_text(ZONES_CSV)
    assert build(tmp_path, tmp_path / "out") == {"Kept": 5}
    con = queries.connect(tmp_path / "out")
    totals = queries.totals(con, Filters((JAN,)))
    assert (totals["trips"], totals["avg_fare"], totals["avg_minutes"]) == (5, 10.0, 10.0)
    assert (totals["no_fare"], totals["no_time"]) == (3, 1)
    # 6 timed miles in 30 minutes; the 9 untimed miles must not inflate the speed
    assert queries.by_hour(con, Filters((JAN,))).loc[8, "mph"] == 12.0


def test_hours_are_averaged_over_the_selected_days_only(built):
    _, con = built
    hours = queries.by_hour(con, Filters((JAN,), weekdays=(1,)))
    assert len(hours) == 24
    # Three 8 am trips over the two Mondays with trips
    assert hours.loc[8, "trips"] == 3
    assert hours.loc[8, "trips_per_day"] == 1.5


def test_a_trip_past_midnight_belongs_to_its_pickup_day(built):
    _, con = built
    grid = queries.by_weekday_hour(con, Filters((JAN,)))
    busy = grid[grid["trips_per_day"] > 0]
    assert (6, 23) in set(zip(busy["weekday"], busy["hour"], strict=True))
    assert 7 not in set(busy["weekday"])


def test_averages_are_weighted_by_trips(built):
    _, con = built
    totals = queries.totals(con, Filters((JAN,), weekdays=(1,), borough="Manhattan"))
    assert totals["trips"] == 2
    assert totals["avg_fare"] == 15.0
    assert totals["avg_miles"] == 3.0


def test_unknown_zone_is_not_ranked_but_still_counts_in_the_share(built):
    _, con = built
    zones = queries.by_zone(con, Filters((JAN,)))
    assert set(zones["zone"]) == {"Midtown", "JFK Airport"}
    assert zones["share"].sum() == pytest.approx(4 / 5)


def test_months_compare_per_day(built):
    _, con = built
    months = queries.by_month(con, Filters((JAN, FEB), weekdays=(1,))).set_index("month")
    assert months.loc[JAN, "trips_per_day"] == 2.0
    assert months.loc[FEB, "trips_per_day"] == 1.0


def test_every_date_with_trips_is_listed_even_for_a_quiet_borough(built):
    _, con = built
    dates = queries.by_date(con, Filters((JAN,), borough="Queens"))
    assert dates["date"].dt.day.tolist() == [6, 11, 13]
    assert dates["trips"].tolist() == [0, 1, 1]


@pytest.mark.skipif(
    not Path("data/summary/trips.parquet").exists(), reason="summary data not built"
)
def test_app_runs_and_filters():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not app.exception
    before = app.metric[0].value
    app.selectbox[0].select("Queens").run()
    assert not app.exception
    assert app.metric[0].value != before
    app.button_group[0].set_value([]).run()
    assert not app.exception
    assert "at least one weekday" in app.info[0].value
