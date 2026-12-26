"""Write the headline results and the cleaning table into the README."""

from pathlib import Path

import pandas as pd

from experiments.report import replace_block, table
from taxi import charts, queries
from taxi.queries import WEEKDAYS, Filters

README = Path("README.md")


def findings() -> str:
    con = queries.connect()
    year = Filters(tuple(queries.months(con)))
    totals = queries.totals(con, year)
    hours = queries.by_hour(con, year).set_index("hour")
    grid = queries.by_weekday_hour(con, year)
    days = grid.groupby("weekday")["trips_per_day"].sum()
    months = queries.by_month(con, year).set_index("month")["trips_per_day"]
    dates = queries.by_date(con, year).set_index("date")["trips"]
    zones = queries.by_zone(con, year)
    weekend = queries.by_zone(con, Filters(year.months, weekdays=(6, 7)))

    def hour(h: int) -> str:
        return f"{charts.clock(h)} to {charts.clock((h + 1) % 24)}"

    def ends(series, name, unit: str = "trips") -> list[str]:
        high, low = series.idxmax(), series.idxmin()
        return [f"{name(high)} ({series[high]:,.0f} {unit})", f"{name(low)} ({series[low]:,.0f})"]

    def month_name(m: str) -> str:
        return f"{pd.Timestamp(m + '-01'):%B}"

    extremes = table(
        ["On an average day", "Most", "Least"],
        [
            ["Hour", *ends(hours["trips_per_day"], hour)],
            ["Weekday", *ends(days, lambda d: WEEKDAYS[d - 1])],
            ["Month", *ends(months, month_name)],
            ["Single date", *ends(dates, lambda d: f"{d.day} {d:%B}")],
        ],
    )
    slow, fast = hours["mph"].idxmin(), hours["mph"].idxmax()
    more = [
        f"- 📍 **Busiest zones:** {', '.join(zones['zone'].head(3))}. "
        f"On weekends: {', '.join(weekend['zone'].head(3))}.",
        f"- 🗽 **{zones.loc[zones['borough'] == 'Manhattan', 'share'].sum():.0%} of all trips** "
        "begin in Manhattan.",
        f"- 🐢 **Slowest hour:** {hour(slow)} with {hours['mph'][slow]:.1f} mph. "
        f"Fastest: {hour(fast)} with {hours['mph'][fast]:.1f} mph.",
        f"- 💵 **Average trip:** {totals['avg_miles']:.1f} miles, {totals['avg_minutes']:.0f} "
        f"minutes, ${totals['avg_fare']:.2f} on the meter.",
    ]
    return extremes + "\n\n" + "\n".join(more)


def cleaning() -> str:
    con = queries.connect()
    report = queries.cleaning_report(con, tuple(queries.months(con)))
    return table(
        ["What happened to the row", "Rows", "Share"],
        [[r.outcome, f"{r.trips:,}", f"{r.share:.2%}"] for r in report.itertuples()],
    )


def update(text: str) -> str:
    return replace_block(replace_block(text, "findings", findings()), "cleaning", cleaning())


if __name__ == "__main__":
    README.write_text(update(README.read_text(encoding="utf-8")), encoding="utf-8")
