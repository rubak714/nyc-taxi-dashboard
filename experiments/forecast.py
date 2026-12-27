"""Can the pickups of next week be predicted, and is machine learning better than a simple rule?

The task: say one week ahead how many trips begin in a zone in a given hour. Only numbers
that are at least seven days old may be used. The model learns from January to October, and
November and December are the exam it has never seen.
"""

from pathlib import Path

import altair as alt
import duckdb
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from experiments.report import table, write_block
from taxi.build import RAW, trips_sql

EXAM = pd.Timestamp("2025-11-01")
ZONES = 50
WEEK = 7 * 24
# Thanksgiving week, and Christmas to New Year.
HOLIDAYS = [("2025-11-24", "2025-11-30"), ("2025-12-22", "2025-12-31")]
METHODS = {
    "last_week": "Same hour last week",
    "four_weeks": "Average of the last 4 weeks",
    "model": "Machine learning",
}
FEATURES = ["zone_id", "hour", "weekday", "last_week", "two_weeks_ago", "four_weeks", "trend"]


def load() -> pd.DataFrame:
    """One row for each hour and zone, also for hours without a trip."""
    con = duckdb.connect()
    con.execute(f"CREATE VIEW trips AS {trips_sql(RAW)}")
    return con.execute(
        f"""
        WITH kept AS (
            SELECT zone_id, date_trunc('hour', pickup) AS time FROM trips WHERE problem IS NULL
        ),
        -- The busiest zones, chosen without looking at the exam months.
        busiest AS (
            SELECT zone_id FROM kept
            WHERE time < TIMESTAMP '{EXAM}' AND zone_id NOT IN (264, 265)
            GROUP BY zone_id ORDER BY count(*) DESC LIMIT {ZONES}
        ),
        hours AS (
            SELECT unnest(generate_series(
                TIMESTAMP '2025-01-01', TIMESTAMP '2025-12-31 23:00', INTERVAL 1 HOUR)) AS time
        )
        SELECT zone_id, time, count(kept.time) AS trips
        FROM hours CROSS JOIN busiest LEFT JOIN kept USING (zone_id, time)
        GROUP BY ALL ORDER BY zone_id, time
        """
    ).df()


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    by_zone = df.groupby("zone_id")["trips"]
    weeks = pd.concat([by_zone.shift(WEEK * n) for n in (1, 2, 3, 4)], axis=1)
    # How busy the zone was in the last known week, compared with the week before it.
    total = by_zone.transform(lambda s: s.rolling(WEEK).sum())
    known = total.groupby(df["zone_id"])
    return df.assign(
        hour=df["time"].dt.hour,
        weekday=df["time"].dt.day_of_week,
        last_week=weeks.iloc[:, 0],
        two_weeks_ago=weeks.iloc[:, 1],
        four_weeks=weeks.mean(axis=1, skipna=False),
        trend=known.shift(WEEK) / known.shift(2 * WEEK),
    ).dropna()


def error(truth: pd.Series, guess: pd.Series) -> float:
    """All misses added up, as a share of all trips."""
    return float((truth - guess).abs().sum() / truth.sum())


def predict(df: pd.DataFrame) -> pd.DataFrame:
    learn, exam = df[df["time"] < EXAM], df[df["time"] >= EXAM].copy()
    model = HistGradientBoostingRegressor(
        loss="absolute_error", categorical_features=["zone_id"], max_iter=300, random_state=0
    )
    model.fit(learn[FEATURES], learn["trips"])
    exam["model"] = model.predict(exam[FEATURES])
    return exam


def results(exam: pd.DataFrame) -> str:
    day = exam["time"].dt.normalize()
    holiday = pd.concat([day.between(*span) for span in HOLIDAYS], axis=1).any(axis=1)
    parts = [exam, exam[~holiday], exam[holiday]]
    rows = [
        [name, *(f"{error(part['trips'], part[column]):.1%}" for part in parts)]
        for column, name in METHODS.items()
    ]
    return table(["Method", "Whole exam", "Normal weeks", "Holiday weeks"], rows)


def chart(exam: pd.DataFrame) -> alt.Chart:
    """How far off each method was, for each week that starts on a Monday inside the exam."""
    monday = exam["time"].dt.normalize() - pd.to_timedelta(exam["time"].dt.day_of_week, "D")
    rows = [
        {"week": week, "method": name, "miss": error(part["trips"], part[column])}
        for week, part in exam.groupby(monday)
        if week >= EXAM
        for column, name in METHODS.items()
    ]
    return (
        alt.Chart(pd.DataFrame(rows))
        .mark_line(point=alt.OverlayMarkDef(size=60), strokeWidth=2)
        .encode(
            x=alt.X(
                "week:O",
                timeUnit="utcyearmonthdate",
                title="Week beginning",
                axis=alt.Axis(format="%-d %b", labelAngle=0),
            ),
            y=alt.Y("miss:Q", title="How far off", axis=alt.Axis(format="%", tickCount=5)),
            color=alt.Color(
                "method:N",
                title=None,
                scale=alt.Scale(
                    domain=list(METHODS.values()), range=["#257de0", "#f47230", "#00b894"]
                ),
                legend=alt.Legend(orient="top", labelLimit=300),
            ),
        )
        .properties(width=720, height=280, background="white")
        .configure_view(stroke=None)
    )


if __name__ == "__main__":
    exam = predict(add_features(load()))
    for page in ("docs/experiments.md", "README.md"):
        write_block(Path(page), "forecast", results(exam))
    chart(exam).save("docs/diagrams/forecast.svg")
