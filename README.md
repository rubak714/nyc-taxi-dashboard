# NYC Taxi Dashboard

When and where do New York's yellow taxis get busy? This dashboard answers that from all
48.7 million yellow taxi records the city published for 2025. DuckDB queries the Parquet files
directly, and Streamlit shows the result.

![Dashboard showing pickups by hour, a weekday heatmap, the busiest zones and a month comparison](docs/screenshot.png)

Filter by month range, weekday and pickup borough. Every chart has a table view.

## What the 2025 data shows

- **6 pm to 7 pm is the busiest pickup hour**, with 8,517 trips on an average day. 4 am is the quietest, with 946.
- **Saturday is the busiest day** (140,832 trips) and Monday the quietest (108,933).
- **Upper East Side South is the busiest zone overall.** On weekends JFK Airport and the East Village lead instead.
- **May was the busiest month** (141,154 trips a day) and January the quietest (107,326).

## Run it

Tested with Python 3.13.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The summary files the dashboard needs are in the repo (7 MB), so there is nothing to download.

To rebuild them from the raw data (about 830 MB):

```bash
python -m taxi.download          # or a sample: --months 1 2
python -m taxi.build
```

The build summarises whatever months are in `data/raw`.

## How it works

```
TLC Parquet files ──> taxi/build.py ──> data/summary/*.parquet ──> app.py
   48.7M rows         DuckDB: clean,       7 MB, committed         Streamlit
                      then aggregate
```

`build.py` stores totals per month, weekday, hour and zone. It stores totals rather than averages
so that any filter combination can be re-aggregated correctly. On a 4-core machine the
build takes about 5 seconds.

Charts show trips **per day**, so a 28-day February compares fairly with a 31-day month, and
choosing one weekday divides by the number of those weekdays only.

## What was cleaned out

2,179,751 rows (4.5%) were removed. Each is counted once, under the first rule it breaks:

| Reason | Rows |
|---|---:|
| Zero or missing distance | 1,347,474 |
| Refund or correction entry (negative fare) | 801,529 |
| Longer than 6 hours | 14,844 |
| Average speed above 80 mph | 13,466 |
| Drop-off before pickup | 2,224 |
| Pickup outside the file's month | 214 |

### Two traps in the data

The obvious filters, "fare above zero" and "drop-off after pickup", would have deleted about
2.4 million more real trips:

- **Negative fares on app-booked trips.** About 1 in 6 "flex fare" trips (payment type 0) has a negative
  fare from January to November, and almost none in December. In May, the month I checked, none
  of them had a matching positive entry, so they are not refunds. Removing them
  makes December look 8% busier than November, when it was really 1% quieter.
- **Missing drop-off times.** One vendor (ID 7) reports every drop-off as the same second as the pickup.

These trips count as pickups, but the unusable fare or duration is left out of the averages.
Fares above $1,000 are treated the same way; the largest was $863,372.

## Limits

- Yellow taxis only. Uber, Lyft and green cabs are not included.
- Some rows with zero distance may be real trips whose distance was not recorded. They are removed anyway.
- Trips with an unknown zone, or one outside the city, count in totals but are not ranked.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests run the real pipeline on a few invented trips with answers worked out by hand, and
open the dashboard to check its filters.

## Source

[NYC Taxi & Limousine Commission trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
