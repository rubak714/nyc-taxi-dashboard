# 🚕 NYC Taxi Dashboard

**When and where do New York's yellow taxis get busy?** This dashboard answers it with all 48.7 million
records the city published for 2025, and shows openly what is wrong with them.

[![CI](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-SQL-FFC72C?logo=duckdb&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Altair](https://img.shields.io/badge/Altair-charts-6A4CE2)
![Parquet](https://img.shields.io/badge/Parquet-48.7M%20rows-257DE0)
![Real open data](https://img.shields.io/badge/data-real%2C%20open-0F766E)
[![License: MIT](https://img.shields.io/badge/license-MIT-0F766E)](LICENSE)

![The dashboard: headline numbers, pickups by hour, by weekday, and the average speed](docs/screenshots/dashboard.png)

> [!IMPORTANT]
> **The trips are real, the errors in them too.** An AI assistant wrote most of this project, and I say
> [exactly which parts](docs/AI_ASSISTANCE.md).

⏱️ **In a hurry?** Look at the [results](#-results), at [what the data tried to hide](#-what-the-data-tried-to-hide)
and at [the case of the missing miles](docs/FOOTPRINTS.md#%EF%B8%8F-the-case-of-the-missing-miles).

| 🔎 Understand | 🛠️ Use | ✅ Check |
|---|---|---|
| [The problem](#-the-problem) | [Start it](#-start-it) | [Results](#-results) |
| [How it works](#-how-it-works) | [Look around](#%EF%B8%8F-look-around) | [What was cleaned out](#-what-was-cleaned-out) |
| [Decisions](#-decisions-and-their-price) | [Troubleshooting](docs/TROUBLESHOOTING.md) | [What the data tried to hide](#-what-the-data-tried-to-hide) |
| [Engineering Footprints](#-rubaiyas-engineering-footprints) | [The data](docs/DATA.md) | [Tests](#-tests) |
| [Real work](#-what-it-has-to-do-with-real-work) | [Changelog](CHANGELOG.md) | [Limits](#-limits) |

## 🧭 The problem

Counting trips is easy. The difficult part is to know which rows are trips:

- A **refund** looks like a trip with a negative fare. But most negative fares are no refunds.
- A trip with **zero miles** looks like a mistake. But most of these taxis drove for a quarter of an hour.
- An **average fare** that jumps looks like news. But only the meaning of a column had changed.

**Goals:** show the busy hours, days and places of a whole year, remove only what is really broken, and
count everything that is removed.

**Not a goal:** predicting demand, or describing all traffic in New York.

## 🧩 How it works

![Block diagram: raw trips are cleaned with DuckDB, summarised, queried and shown with Streamlit. Six questions decide whether a row is a trip, and three broken columns are ignored without losing the trip](docs/diagrams/how-it-works.svg)

| Part | Job |
|---|---|
| `taxi/download.py` | loads the monthly files and the zone names |
| `taxi/build.py` | asks every row six questions and writes totals, in about 5 seconds |
| `taxi/queries.py` | one SQL function for each chart, all with the same filters |
| `taxi/charts.py` | the charts, one colour for each subject |
| `app.py` | the page |

The life of a row and what happens after a click: [architecture](docs/ARCHITECTURE.md). Every file and
column: [the data](docs/DATA.md)

## 🚀 Start it

Tested with Python 3.13.

```bash
git clone https://github.com/rubak714/nyc-taxi-dashboard.git
cd nyc-taxi-dashboard
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The page opens at <http://localhost:8501>.

The summary files the dashboard needs are in the repo (6 MB), so there is nothing to download.

To rebuild them from the raw data (about 830 MB):

```bash
python -m taxi.download          # or a sample: --months 1 2
python -m taxi.build
```

The build summarises whatever months are in `data/raw`. Something does not work?
[Troubleshooting](docs/TROUBLESHOOTING.md)

## 🗺️ Look around

Filter by month, weekday and pickup borough. All charts follow, and the numbers behind them are one
click away under "View as table".

![Map of the pickup zones next to a ranking of the 15 busiest zones](docs/screenshots/places.png)

![Trips and fares for each month, and the trips of every single day](docs/screenshots/year.png)

<details>
<summary>🌉 The same page for weekends in Brooklyn, where the busiest hour is midnight</summary>

![The dashboard with only Saturday, Sunday and Brooklyn selected](docs/screenshots/brooklyn-weekend.png)

</details>

## 📊 Results

<!-- findings:start -->
| On an average day | Most | Least |
|---|---:|---:|
| Hour | 6 pm to 7 pm (9,276 trips) | 4 am to 5 am (950) |
| Weekday | Sat (141,220 trips) | Mon (111,333) |
| Month | May (144,368 trips) | January (109,205) |
| Single date | 1 November (179,578 trips) | 25 December (66,283) |

- 📍 **Busiest zones:** Upper East Side South, Midtown Center, JFK Airport. On weekends: JFK Airport, East Village, Upper East Side South.
- 🗽 **86% of all trips** begin in Manhattan.
- 🐢 **Slowest hour:** 5 pm to 6 pm with 10.2 mph. Fastest: 5 am to 6 am with 20.6 mph.
- 💵 **Average trip:** 3.5 miles, 17 minutes, $19.67 on the meter.
<!-- findings:end -->

A script writes these numbers, nobody types them, and a test fails when they are out of date.

## 🧹 What was cleaned out

Each row is counted once, under the first rule it breaks:

<!-- cleaning:start -->
| What happened to the row | Rows | Share |
|---|---:|---:|
| Kept | 47,488,785 | 97.47% |
| Refund or correction entry | 801,529 | 1.65% |
| No distance and no sign of a trip | 401,540 | 0.82% |
| Longer than 6 hours | 14,844 | 0.03% |
| Average speed above 80 mph | 13,466 | 0.03% |
| Drop-off before pickup | 2,224 | 0.00% |
| Pickup outside the file's month | 214 | 0.00% |
<!-- cleaning:end -->

## 🐞 What the data tried to hide

Some rows are real trips with one broken column. The first version of this project deleted many of them,
and the result was wrong.

| What it looks like | What it really is | What happens here |
|---|---|---|
| 946,000 trips with 0 miles | real trips, [most of them from 4 pm to 8 pm on working days](docs/experiments.md) | kept, only the distance is ignored |
| 2 million flex fares below zero | app-booked trips, [practically none has a paid twin](docs/experiments.md) | kept, only the fare is ignored |
| Average fare rises in December | [the flex fare column is filled differently](docs/experiments.md) | the average uses metered trips only |
| 529,000 trips that end when they begin | one vendor sends no drop-off time | kept, only the duration is ignored |
| A fare of $863,372 | a mistake | fares above $1,000 are ignored |

The usual one-line filter would have lost 7% of all trips, and 12% in the evening rush. December would
have looked 7.6% busier than November, although it was 0.4% quieter.

## 👣 Rubaiya's Engineering Footprints

The path to this dashboard, with its wrong turns. The [whole page](docs/FOOTPRINTS.md) takes five minutes.

| | |
|---|---|
| 🌱 **Curiosity Before Code** | Did a taxi with zero miles drive? Mostly yes |
| 🏛️ **The Failure Museum** | Five real mistakes that all looked fine |
| 🕵️ **The Case of the Missing Miles** | How one doubtful sentence led to 946,000 trips |
| 💬 **Rubaiya Asked, Claude Checked** | Four requests that changed the project |

## 🧠 Decisions and their price

| Decision | Why | The price |
|---|---|---|
| DuckDB reads the raw files directly | 48.7 million rows do not have to fit into memory | the rules are SQL inside Python |
| Small summary files in the repository | the page runs directly after `git clone` | they are rebuilt when a rule changes |
| Totals, never averages | every filter gives a correct average | more columns |
| Trips per day | February is shorter than March | one more division |

All of them, with the alternatives: [technical decisions](docs/TECHNICAL_DECISIONS.md)

## 🏭 What it has to do with real work

| In this project | In a company |
|---|---|
| Six rules, and a count for each | a data quality report |
| Raw files, clean step, small summary, page | a data pipeline with a report at its end |
| A test that compares the README with the data | numbers in a presentation that are still true next month |
| Asking what the removed rows have in common | finding a broken source system |

## 🚧 Limits

The most important limits: only yellow taxis, only 2025, and nobody can count the people who found no
taxi. The totals were not compared with the official monthly reports. The [full list](docs/LIMITATIONS.md)
also says which explanations are only guesses.

## 🧪 Tests

| Level | What it checks |
|---|---|
| Cleaning | a few invented trips with answers worked out by hand, one for each rule |
| Summary | no trip is lost between the files, and no day of the year is missing |
| Page | the dashboard opens, and the filters change the numbers |
| Documents | the numbers in this README match the data, and the links work |

```bash
pip install -r requirements-dev.txt
pytest
```

GitHub runs them on every push. The [experiments](docs/experiments.md) need the raw files, so they run
only on request. Eight steps to check this project yourself: [check it yourself](docs/check-it-yourself.md)

<details>
<summary>📁 Folders in this repository</summary>

```
app.py            the page
taxi/             download, cleaning, queries, charts, zone shapes
data/summary/     the small files the page reads
experiments/      the cleaning rules on trial, and the script for the results
tests/            automatic tests
docs/             architecture, data, decisions, experiments, footprints
```

</details>

<details>
<summary>📖 Sources</summary>

- [TLC trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) and its
  [data dictionary](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf)
- [DuckDB and Parquet](https://duckdb.org/docs/current/data/parquet/overview)
- [Streamlit](https://docs.streamlit.io/) and [Altair](https://altair-viz.github.io/)
- The idea: [7 Coding Projects You Can Start Friday and Finish by Sunday](https://positive-bike-4d9.notion.site/7-Coding-Projects-You-Can-Start-Friday-and-Finish-by-Sunday-434d86ed222e81e2b2a5d24d654f8114)
- Coding guidelines: [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)

</details>

## 🙋 Who made this

I am Rubaiya. I have a Master's degree in IT, I live in Germany, and I am interested in machine learning
and IT infrastructure. I chose the project, asked for more than the basic version, and set the rules for
honesty and style.

Claude, an AI assistant, designed and wrote the code, the tests, the experiments and the first version
of the documents. It also found the errors in the data. What I have personally reviewed is recorded in
[AI assistance](docs/AI_ASSISTANCE.md), and my own runs go into
[check it yourself](docs/check-it-yourself.md#my-own-runs).
