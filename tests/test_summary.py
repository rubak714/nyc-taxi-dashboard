"""Checks the committed summary files against each other, so a half-finished rebuild fails."""

import duckdb
import pytest

from taxi import queries


@pytest.fixture(scope="module")
def con():
    return queries.connect()


def one(con: duckdb.DuckDBPyConnection, sql: str):
    return con.execute(sql).fetchone()[0]


def test_every_kept_row_is_in_the_other_files(con):
    kept = one(con, "SELECT sum(trips) FROM cleaning WHERE outcome = 'Kept'")
    assert one(con, "SELECT sum(trips) FROM trips") == kept
    assert one(con, "SELECT sum(trips) FROM daily") == kept


def test_no_day_of_the_year_is_missing(con):
    assert one(con, "SELECT count(DISTINCT date) FROM daily") == 365


def test_every_pickup_zone_has_a_name(con):
    assert one(con, "SELECT count(*) FROM trips ANTI JOIN zones USING (zone_id)") == 0


def test_partial_counts_never_exceed_the_trips(con):
    too_many = """SELECT count(*) FROM trips
                  WHERE greatest(fare_trips, measured_trips, timed_trips) > trips"""
    assert one(con, too_many) == 0
