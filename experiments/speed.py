"""Why are there summary files, if DuckDB can read the raw data directly?"""

import statistics
import time
from collections.abc import Callable
from pathlib import Path

import duckdb

from experiments.report import table, write_block
from taxi import queries
from taxi.build import RAW, SUMMARY, trips_sql


def seconds(work: Callable[[], object]) -> float:
    """The middle of five runs, so one slow run does not decide."""
    runs = []
    for _ in range(5):
        start = time.perf_counter()
        work()
        runs.append(time.perf_counter() - start)
    return statistics.median(runs)


if __name__ == "__main__":
    raw = duckdb.connect()
    raw.execute(f"CREATE VIEW trips AS {trips_sql(RAW)}")
    summary = queries.connect()
    everything = queries.Filters(tuple(queries.months(summary)))

    question = "SELECT hour(pickup), count(*) FROM trips WHERE problem IS NULL GROUP BY 1"
    from_raw = seconds(lambda: raw.execute(question).fetchall())
    from_summary = seconds(lambda: queries.by_hour(summary, everything))

    def megabytes(folder: Path, pattern: str) -> str:
        return f"{sum(f.stat().st_size for f in folder.glob(pattern)) / 1e6:.0f} MB"

    rows = [
        ["Raw trips", megabytes(RAW, "*.parquet"), f"{from_raw * 1000:.0f} ms"],
        ["Summary files", megabytes(SUMMARY, "*"), f"{from_summary * 1000:.0f} ms"],
    ]
    header = ["Pickups by hour, from", "Size", "Time for one chart"]
    write_block(Path("docs/experiments.md"), "speed", table(header, rows))
