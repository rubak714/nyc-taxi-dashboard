# 🚕 NYC Taxi Dashboard

### When and where do New York's yellow taxis get busy?

[![CI](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml)

## 👋 Hi, I am Rubaiya

I have a Master's degree in IT, I am based in Germany, and I am interested in machine learning
and IT infrastructure. This project takes all 48.7 million yellow taxi records New York published for
2025 and turns them into one page you can filter.

> **To be clear from the start:** Claude, an AI assistant, wrote the code, the tests and this
> page. Who did what is in [How this was built](#%EF%B8%8F-how-this-was-built-honestly).

![Dashboard showing pickups by hour, a weekday heatmap, the busiest zones and a month comparison](docs/screenshot.png)

You can filter by month range, weekday and pickup borough. Every chart also has a table view,
so nobody has to read values off a colour.

## 📊 What the 2025 data shows

- **6 pm to 7 pm is the busiest pickup hour**, with 8,517 trips on an average day. 4 am is the quietest, with 946.
- **Saturday is the busiest day** (140,832 trips) and Monday the quietest (108,933).
- **Upper East Side South is the busiest zone overall.** On weekends JFK Airport and the East Village lead instead.
- **May was the busiest month** (141,154 trips a day) and January the quietest (107,326).

## 🚀 Run it

Tested with Python 3.13.

```bash
git clone https://github.com/rubak714/nyc-taxi-dashboard.git
cd nyc-taxi-dashboard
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

## 🗺️ How it works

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

## 🧹 What was cleaned out

2,179,751 rows (4.5%) were removed. Each is counted once, under the first rule it breaks:

| Reason | Rows |
|---|---:|
| Zero or missing distance | 1,347,474 |
| Refund or correction entry (negative fare) | 801,529 |
| Longer than 6 hours | 14,844 |
| Average speed above 80 mph | 13,466 |
| Drop-off before pickup | 2,224 |
| Pickup outside the file's month | 214 |

### 🧩 Two traps in the data

The obvious filters, "fare above zero" and "drop-off after pickup", would have deleted about
2.4 million more trips that look real:

- **Negative fares on app-booked trips.** About 1 in 6 "flex fare" trips (payment type 0) has a negative
  fare from January to November, and almost none in December. Claude checked May, and none
  of them had a matching positive entry, so they do not look like refunds. Removing them
  makes December look 8% busier than November, when it was really 1% quieter.
- **Missing drop-off times.** One vendor (ID 7) reports every drop-off as the same second as the pickup.

These trips count as pickups, but the unusable fare or duration is left out of the averages.
Fares above $1,000 are treated the same way; the largest was $863,372.

## 🚧 What it cannot tell you

- Yellow taxis only. Uber, Lyft and green cabs are not included.
- Some rows with zero distance may be real trips whose distance was not recorded. They are removed anyway.
- Trips with an unknown zone, or one outside the city, count in totals but are not ranked.

## ✅ Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests run the real pipeline on a few invented trips with answers worked out by hand, and
open the dashboard to check its filters.

## 🛠️ How this was built (honestly)

The idea comes from a public list,
[7 Coding Projects You Can Start Friday and Finish by Sunday](https://positive-bike-4d9.notion.site/7-Coding-Projects-You-Can-Start-Friday-and-Finish-by-Sunday-434d86ed222e81e2b2a5d24d654f8114).
I asked Claude to build it and to take it further than the list does.

| Job | 🤖 Claude | 🙋 Me |
|---|:---:|:---:|
| Picked the project and asked for more than the basic version | | ✅ |
| Chose the coding guidelines in [CLAUDE.md](CLAUDE.md) | | ✅ |
| Asked for this section, so nobody has to guess | | ✅ |
| Chose the extras: heatmap, full year, summary files, tests | ✅ | |
| Wrote the code, the tests and this README | ✅ | |
| Found the two data traps and decided how to handle them | ✅ | |
| Ran the build and the tests, and took the screenshot | ✅ | |
| Owns this repository and every claim in it | | ✅ |

**What the list asked for:** one month of trips, pickups by hour and weekday, zone names, a weekday
filter, and a full year as a stretch goal.

**What was added:** the weekday heatmap, borough and month filters, the summary files that let
it run without a download, the cleaning report, and automated tests.

## 🙏 Source and thanks

- Data: [NYC Taxi & Limousine Commission trip records](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- Coding guidelines: [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)
