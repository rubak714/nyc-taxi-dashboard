"""Altair charts. Each subject keeps one colour, and value ramps go from light to dark."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from taxi.queries import WEEKDAYS

BLUE = "#257de0"  # trips
GREEN = "#00b894"  # speed
ORANGE = "#f47230"  # places, and the weekend
RAMP = ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"]
WARM_RAMP = ["#fdebdf", "#f9b48d", "#f47230", "#b94a12", "#7a2d06"]
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

# 0 -> "12 am", 13 -> "1 pm"
HOUR_LABEL = "(datum.value % 12 || 12) + (datum.value < 12 ? ' am' : ' pm')"
# 0, 500, 2k
COUNT_LABEL = "datum.value >= 1000 ? format(datum.value, '~s') : format(datum.value, ',')"
PER_DAY = alt.Tooltip("trips_per_day:Q", title="Trips per day", format=",.0f")


def _style(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure_view(stroke=None)
        .configure_axis(
            labelColor=MUTED,
            titleColor=MUTED,
            titleFontWeight="normal",
            gridColor=GRID,
            domainColor=GRID,
            ticks=False,
            labelPadding=6,
            labelFontSize=12,
            titleFontSize=12,
        )
        .configure_legend(labelColor=MUTED, titleColor=MUTED, titleFontWeight="normal")
    )


def clock(hour: int) -> str:
    return f"{hour % 12 or 12} {'am' if hour < 12 else 'pm'}"


def hour_bars(df: pd.DataFrame) -> alt.Chart:
    df = df.assign(clock=df["hour"].map(clock))
    base = alt.Chart(df).encode(
        x=alt.X(
            "hour:O",
            title=None,
            axis=alt.Axis(labelExpr=HOUR_LABEL, labelAngle=0, values=list(range(0, 24, 3))),
        ),
        y=alt.Y(
            "trips_per_day:Q",
            title="Trips per day",
            axis=alt.Axis(labelExpr=COUNT_LABEL, tickCount=5),
        ),
        tooltip=[
            alt.Tooltip("clock:N", title="Pickup hour"),
            PER_DAY,
            alt.Tooltip("mph:Q", title="Average speed (mph)", format=".1f"),
        ],
    )
    bars = base.mark_bar(color=BLUE, width={"band": 0.72}, cornerRadiusEnd=4)
    peak = (
        base.transform_window(
            rank="row_number()", sort=[alt.SortField("trips_per_day", order="descending")]
        )
        .transform_filter("datum.rank == 1")
        .mark_text(dy=-8, color=INK, fontSize=12)
        .encode(text=alt.Text("trips_per_day:Q", format=",.0f"))
    )
    return _style((bars + peak).properties(height=300))


def speed_line(df: pd.DataFrame) -> alt.Chart:
    df = df.dropna(subset="mph").assign(clock=df["hour"].map(clock))
    base = alt.Chart(df).encode(
        x=alt.X(
            "hour:O",
            title=None,
            axis=alt.Axis(labelExpr=HOUR_LABEL, labelAngle=0, values=list(range(0, 24, 3))),
        ),
        y=alt.Y("mph:Q", title="Miles per hour", axis=alt.Axis(tickCount=5)),
        tooltip=[
            alt.Tooltip("clock:N", title="Pickup hour"),
            alt.Tooltip("mph:Q", title="Average speed (mph)", format=".1f"),
        ],
    )
    area = base.mark_area(color=GREEN, opacity=0.1)
    line = base.mark_line(color=GREEN, strokeWidth=2, strokeJoin="round", strokeCap="round")
    dots = base.mark_circle(color=GREEN, size=70, stroke="white", strokeWidth=2, opacity=1)
    ends = df.loc[[df["mph"].idxmin(), df["mph"].idxmax()]]
    labels = (
        base.properties(data=ends)
        .mark_text(dy=-14, color=INK, fontSize=12)
        .encode(text=alt.Text("mph:Q", format=".1f"))
    )
    return _style((area + line + dots + labels).properties(height=300))


def weekday_heatmap(df: pd.DataFrame) -> alt.Chart:
    df = df.assign(day=df["weekday"].map(lambda d: WEEKDAYS[d - 1]), clock=df["hour"].map(clock))
    return _style(
        alt.Chart(df)
        .mark_rect(stroke="white", strokeWidth=2, cornerRadius=2)
        .encode(
            x=alt.X(
                "hour:O",
                title=None,
                axis=alt.Axis(
                    labelExpr=HOUR_LABEL, labelAngle=0, values=list(range(0, 24, 3)), domain=False
                ),
            ),
            y=alt.Y("day:O", title=None, sort=WEEKDAYS, axis=alt.Axis(domain=False)),
            color=alt.Color(
                "trips_per_day:Q",
                title="Trips per hour",
                scale=alt.Scale(range=RAMP, domainMin=0),
                legend=alt.Legend(orient="bottom", labelExpr=COUNT_LABEL, gradientLength=220),
            ),
            tooltip=[
                alt.Tooltip("day:N", title="Weekday"),
                alt.Tooltip("clock:N", title="Pickup hour"),
                alt.Tooltip("trips_per_day:Q", title="Average trips", format=",.0f"),
            ],
        )
        .properties(height=alt.Step(31))
    )


def weekday_bars(df: pd.DataFrame) -> alt.Chart:
    """Expects the weekday x hour table and adds up the hours of each day."""
    df = df.groupby("weekday", as_index=False)["trips_per_day"].sum()
    df["day"] = df["weekday"].map(lambda d: WEEKDAYS[d - 1])
    df["part"] = df["weekday"].map(lambda d: "Weekend" if d > 5 else "Working week")
    base = alt.Chart(df).encode(
        x=alt.X("day:O", title=None, sort=WEEKDAYS, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("trips_per_day:Q", title="Trips per day", axis=alt.Axis(labelExpr=COUNT_LABEL)),
        tooltip=[alt.Tooltip("day:N", title="Weekday"), PER_DAY],
    )
    bars = base.mark_bar(width={"band": 0.5}, cornerRadiusEnd=4).encode(
        color=alt.Color(
            "part:N",
            title=None,
            scale=alt.Scale(domain=["Working week", "Weekend"], range=[BLUE, ORANGE]),
            legend=alt.Legend(orient="top"),
        )
    )
    labels = base.mark_text(dy=-8, color=INK, fontSize=12).encode(
        text=alt.Text("trips_per_day:Q", format=",.0f")
    )
    return _style((bars + labels).properties(height=300))


def month_line(df: pd.DataFrame) -> alt.Chart:
    df = df.assign(date=pd.to_datetime(df["month"] + "-01"))
    base = alt.Chart(df).encode(
        x=alt.X(
            "yearmonth(date):T",
            title=None,
            scale=alt.Scale(padding=32),  # room for a label on the first or last month
            axis=alt.Axis(format="%b", tickCount="month", grid=False, labelAngle=0),
        ),
        y=alt.Y(
            "trips_per_day:Q",
            title="Trips per day",
            scale=alt.Scale(zero=True),
            axis=alt.Axis(labelExpr=COUNT_LABEL, tickCount=5),
        ),
        tooltip=[
            alt.Tooltip("yearmonth(date):T", title="Month", format="%B %Y"),
            PER_DAY,
            alt.Tooltip("trips:Q", title="Total trips", format=","),
            alt.Tooltip("avg_fare:Q", title="Average fare", format="$.2f"),
            alt.Tooltip("mph:Q", title="Average speed (mph)", format=".1f"),
        ],
    )
    line = base.mark_line(color=BLUE, strokeWidth=2, strokeJoin="round", strokeCap="round")
    dots = base.mark_circle(color=BLUE, size=90, stroke="white", strokeWidth=2, opacity=1)
    # Label only the busiest month (above its dot) and the quietest (below).
    busiest, quietest = df["trips_per_day"].idxmax(), df["trips_per_day"].idxmin()

    def label(row: int, dy: int) -> alt.Chart:
        return (
            base.properties(data=df.loc[[row]])
            .mark_text(dy=dy, color=INK, fontSize=12)
            .encode(text=alt.Text("trips_per_day:Q", format=",.0f"))
        )

    labels = label(busiest, -14) + label(quietest, 18)
    return _style((line + dots + labels).properties(height=300))


def zone_bars(df: pd.DataFrame) -> alt.Chart:
    base = alt.Chart(df).encode(
        y=alt.Y(
            "zone:N",
            title=None,
            sort=None,
            axis=alt.Axis(labelLimit=220, labelColor=INK, domain=False),
        ),
        x=alt.X(
            "trips_per_day:Q",
            axis=None,
            scale=alt.Scale(domain=[0, float(df["trips_per_day"].max()) * 1.12]),
        ),
        tooltip=[
            alt.Tooltip("zone:N", title="Zone"),
            alt.Tooltip("borough:N", title="Borough"),
            PER_DAY,
            alt.Tooltip("trips:Q", title="Total trips", format=","),
            alt.Tooltip("share:Q", title="Share of trips", format=".1%"),
        ],
    )
    bars = base.mark_bar(color=ORANGE, size=14, cornerRadiusEnd=4)
    labels = base.mark_text(align="left", dx=6, color=MUTED, fontSize=12).encode(
        text=alt.Text("trips_per_day:Q", format=",.0f")
    )
    return _style((bars + labels).properties(height=max(120, 26 * len(df))))


def zone_map(df: pd.DataFrame, shapes: Path) -> alt.Chart:
    features = {f["id"]: f for f in json.loads(shapes.read_text())["features"]}
    rows = [
        features[row["zone_id"]] | {"properties": row}
        for row in df.to_dict("records")
        if row["zone_id"] in features
    ]
    return _style(
        alt.Chart(alt.Data(values=rows))
        .mark_geoshape(stroke="white", strokeWidth=0.5)
        .encode(
            # A few Manhattan zones have most trips. The square root keeps the rest visible.
            color=alt.Color(
                "properties.trips_per_day:Q",
                title="Trips per day",
                scale=alt.Scale(type="sqrt", range=WARM_RAMP, domainMin=0),
                legend=alt.Legend(orient="bottom", labelExpr=COUNT_LABEL, gradientLength=220),
            ),
            tooltip=[
                alt.Tooltip("properties.zone:N", title="Zone"),
                alt.Tooltip("properties.borough:N", title="Borough"),
                alt.Tooltip("properties.trips_per_day:Q", title="Trips per day", format=",.1f"),
                alt.Tooltip("properties.share:Q", title="Share of trips", format=".2%"),
            ],
        )
        # The coordinates are already flat, so there is no globe to project.
        .project(type="identity", reflectY=True)
        .properties(height=430)
    )
