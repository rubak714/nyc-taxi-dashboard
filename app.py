"""NYC Taxi Dashboard: when and where yellow taxis get busy."""

import datetime as dt
from pathlib import Path

import streamlit as st

from taxi import charts, queries
from taxi.queries import WEEKDAYS, Filters

SUMMARY = Path(__file__).parent / "data" / "summary"

st.set_page_config(page_title="NYC Taxi Dashboard", page_icon="🚕", layout="wide")


TILE_COLORS = [charts.BLUE, charts.BLUE, charts.BLUE, charts.VIOLET, charts.ORANGE, charts.GREEN]
# White cards on a light page, and a coloured edge on each headline number.
st.html(
    "<style>"
    ".stApp {background: #f6f7f9}"
    "[data-testid='stVerticalBlock'][class*='st-key-card'] {background: white}"
    + "".join(
        f".st-key-tile{i} {{background: white; border-radius: 8px; padding: 12px 16px;"
        f" border-top: 4px solid {color}}}"
        for i, color in enumerate(TILE_COLORS)
    )
    + "</style>"
)


@st.cache_resource
def database():
    return queries.connect(SUMMARY)


def month_name(month: str) -> str:
    return dt.datetime.strptime(month, "%Y-%m").strftime("%b %Y")


def section(icon: str, color: str, title: str) -> None:
    st.subheader(f":{color}[:material/{icon}:] {title}")


def table(df) -> None:
    with st.expander("View as table"):
        st.dataframe(df, hide_index=True, width="stretch")


if not (SUMMARY / "trips.parquet").exists():
    st.error("No summary data yet. Run `python -m taxi.download`, then `python -m taxi.build`.")
    st.stop()

con = database()
all_months = queries.months(con)

st.title("When and where NYC yellow taxis get busy")
# The checker stripe of the classic New York cab.
st.html(
    "<div style='height: 14px; border-radius: 3px; background:"
    " repeating-conic-gradient(#191919 0 25%, #ffc72c 0 50%) 0 0 / 14px 14px'></div>"
)

f_month, f_day, f_borough = st.columns([3, 4, 2])
month_range = (
    f_month.select_slider(
        "Months", all_months, value=(all_months[0], all_months[-1]), format_func=month_name
    )
    if len(all_months) > 1
    else (all_months[0], all_months[0])
)
picked_days = f_day.pills(
    "Weekdays",
    range(1, 8),
    selection_mode="multi",
    default=range(1, 8),
    format_func=lambda d: WEEKDAYS[d - 1],
)
borough = f_borough.selectbox("Pickup borough", ["All boroughs", *queries.boroughs(con)])

if not picked_days:
    st.info("Pick at least one weekday to see the charts.")
    st.stop()

filters = Filters(
    months=tuple(m for m in all_months if month_range[0] <= m <= month_range[1]),
    weekdays=tuple(sorted(picked_days)),
    borough=None if borough == "All boroughs" else borough,
)

totals = queries.totals(con, filters)
if not totals["trips"]:
    st.info("No trips match these filters.")
    st.stop()

hours = queries.by_hour(con, filters)
peak = int(hours.loc[hours["trips"].idxmax(), "hour"])

tiles = [column.container(key=f"tile{i}") for i, column in enumerate(st.columns(6))]
tiles[0].metric(
    "Trips",
    f"{totals['trips'] / 1e6:.1f}M" if totals["trips"] >= 1e6 else f"{int(totals['trips']):,}",
)
tiles[1].metric(
    "Trips per day", format(totals["trips_per_day"], charts.per_day_format(totals["trips_per_day"]))
)
tiles[2].metric("Busiest pickup hour", f"{peak % 12 or 12} to {charts.clock((peak + 1) % 24)}")
tiles[3].metric(
    "Average metered fare",
    f"${totals['avg_fare']:.2f}",
    help="Before tips, tolls and surcharges. App-booked flex fares are left out.",
)
tiles[4].metric(
    f"Average trip, {totals['avg_minutes']:.0f} min", f"{totals['avg_miles']:.1f} miles"
)
tiles[5].metric("Average speed", f"{totals['mph']:.1f} mph")

left, right = st.columns(2)
with left.container(border=True, key="card1", height="stretch"):
    section("schedule", "blue", "Pickups by hour")
    st.altair_chart(charts.hour_bars(hours), width="stretch")
    table(hours)
with right.container(border=True, key="card2", height="stretch"):
    section("calendar_view_month", "blue", "Pickups by weekday and hour")
    grid = queries.by_weekday_hour(con, filters)
    st.altair_chart(charts.weekday_heatmap(grid), width="stretch")
    table(grid.assign(weekday=grid["weekday"].map(lambda d: WEEKDAYS[d - 1])))

left, right = st.columns(2)
with left.container(border=True, key="card3", height="stretch"):
    section("calendar_today", "blue", "Pickups by weekday")
    st.altair_chart(charts.weekday_bars(grid), width="stretch")
with right.container(border=True, key="card4", height="stretch"):
    section("speed", "green", "How fast the taxis move")
    st.altair_chart(charts.speed_line(hours), width="stretch")

zones = queries.by_zone(con, filters)
left, right = st.columns(2)
with left.container(border=True, key="card5", height="stretch"):
    section("map", "orange", "Where trips begin")
    st.altair_chart(charts.zone_map(zones, SUMMARY / "zones.geojson"), width="stretch")
with right.container(border=True, key="card6", height="stretch"):
    section("location_on", "orange", "Busiest pickup zones")
    st.caption("Average trips per day")
    st.altair_chart(charts.zone_bars(zones.head(15)), width="stretch")
    table(zones)

by_month = queries.by_month(con, filters)
if len(by_month) > 1:
    per_day = charts.per_day_format(by_month["trips_per_day"].max())
    left, right = st.columns(2)
    with left.container(border=True, key="card7", height="stretch"):
        section("show_chart", "blue", "Trips month by month")
        st.caption("Per day, so short and long months compare fairly")
        st.altair_chart(
            charts.month_line(by_month, "trips_per_day", "Trips per day", charts.BLUE, per_day),
            width="stretch",
        )
        table(by_month)
    with right.container(border=True, key="card8", height="stretch"):
        section("payments", "violet", "Average metered fare month by month")
        st.caption("Before tips, tolls and surcharges, without app-booked flex fares")
        st.altair_chart(
            charts.month_line(by_month, "avg_fare", "Dollars", charts.VIOLET, "$.2f"),
            width="stretch",
        )

with st.container(border=True, key="card9"):
    section("event", "blue", "Every day")
    dates = queries.by_date(con, filters)
    st.altair_chart(charts.date_line(dates), width="stretch")
    table(dates)

with st.container(border=True, key="card10"):
    section("cleaning_services", "red", "What was cleaned out")
    report = queries.cleaning_report(con, filters.months)
    checks = queries.reconcile_months(con, filters.months)
    if checks["difference"].ne(0).any():
        st.warning("Trip totals disagree. Review the monthly reconciliation before reporting.")
    with st.expander("Reconcile kept trips against the dashboard"):
        st.caption("All weekdays and boroughs. Difference = kept trips minus dashboard trips.")
        st.dataframe(checks, hide_index=True)
        st.download_button(
            "Download monthly reconciliation",
            checks.to_csv(index=False),
            file_name="monthly-reconciliation.csv",
            mime="text/csv",
        )
    raw_rows = int(report["trips"].sum())
    kept = int(report.loc[report["outcome"] == "Kept", "trips"].sum())
    st.markdown(
        f"{raw_rows - kept:,} of {raw_rows:,} raw rows "
        f"({(raw_rows - kept) / raw_rows:.1%}) were removed in these months."
    )
    st.markdown(
        f"In the trips shown, {int(totals['no_fare']):,} have no reliable fare, "
        f"{int(totals['no_distance']):,} no distance and {int(totals['no_time']):,} no "
        "duration. They count as pickups but are left out of the matching averages."
    )
    removed = report[report["outcome"] != "Kept"].assign(share=lambda d: d["share"] * 100)
    st.dataframe(
        removed,
        hide_index=True,
        width="stretch",
        column_config={
            "outcome": "Reason",
            "trips": st.column_config.NumberColumn("Rows removed", format="localized"),
            "share": st.column_config.NumberColumn("Share of raw rows", format="%.2f%%"),
        },
    )

st.caption(
    "Source: [NYC Taxi & Limousine Commission trip records]"
    "(https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Yellow taxis only; "
    "ride-hail and green cabs are not included."
)
