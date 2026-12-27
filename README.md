# 🚕 NYC Taxi Dashboard

**When and where do New York's yellow taxis get busy?** This dashboard answers it with all 48.7 million
records the city published for 2025, and shows openly what is wrong with them.

[![CI](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml)
![Python 3.13](docs/badges/python.svg)
![Data: DuckDB and SQL](docs/badges/duckdb.svg)
![Page: Streamlit](docs/badges/streamlit.svg)
![Charts: Altair](docs/badges/altair.svg)
![Real trips: 48.7 million rows](docs/badges/rows.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![The dashboard: headline numbers, pickups by hour, by weekday, and the average speed](docs/screenshots/dashboard.png)

> [!IMPORTANT]
> **The trips are real, the errors in them too.** An AI assistant wrote most of this project, and I say
> [exactly which parts](docs/AI_ASSISTANCE.md).

⏱️ **In a hurry?** Look at the [results](#-results), at [what the data tried to hide](#-what-the-data-tried-to-hide)
and at [the case of the missing miles](docs/FOOTPRINTS.md#%EF%B8%8F-the-case-of-the-missing-miles).

<table>
<tr><th width="180" align="left">🔎 Understand</th><th width="330" align="left">🛠️ Use</th><th width="330" align="left">✅ Check</th></tr>
<tr><td><a href="#-the-problem">The problem</a></td><td><a href="#-start-it">Start it</a></td><td><a href="#-results">Results</a></td></tr>
<tr><td><a href="#-how-it-works">How it works</a></td><td><a href="#%EF%B8%8F-look-around">Look around</a></td><td><a href="#-what-was-cleaned-out">What was cleaned out</a></td></tr>
<tr><td><a href="#-decisions-and-their-price">Decisions</a></td><td><a href="docs/TROUBLESHOOTING.md">Troubleshooting</a></td><td><a href="#-what-the-data-tried-to-hide">What the data tried to hide</a></td></tr>
<tr><td><a href="#-rubaiyas-engineering-footprints">Engineering Footprints</a></td><td><a href="docs/DATA.md">The data</a></td><td><a href="#-tests">Tests</a></td></tr>
<tr><td><a href="#-what-it-has-to-do-with-real-work">Real work</a></td><td><a href="CHANGELOG.md">Changelog</a></td><td><a href="#-limits">Limits</a></td></tr>
</table>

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

<table>
<tr><th width="280" align="left">Part</th><th width="560" align="left">Job</th></tr>
<tr><td><code>taxi/download.py</code></td><td>loads the monthly files and the zone names</td></tr>
<tr><td><code>taxi/build.py</code></td><td>asks every row six questions and writes totals, in about 5 seconds</td></tr>
<tr><td><code>taxi/queries.py</code></td><td>one SQL function for each chart, all with the same filters</td></tr>
<tr><td><code>taxi/charts.py</code></td><td>the charts, one colour for each subject</td></tr>
<tr><td><code>app.py</code></td><td>the page</td></tr>
</table>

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
<table>
<tr><th width="180" align="left">On an average day</th><th width="330" align="left">Most</th><th width="330" align="left">Least</th></tr>
<tr><td>Hour</td><td>6 pm to 7 pm (9,276 trips)</td><td>4 am to 5 am (950)</td></tr>
<tr><td>Weekday</td><td>Sat (141,220 trips)</td><td>Mon (111,333)</td></tr>
<tr><td>Month</td><td>May (144,368 trips)</td><td>January (109,205)</td></tr>
<tr><td>Single date</td><td>1 November (179,578 trips)</td><td>25 December (66,283)</td></tr>
</table>

- 📍 **Busiest zones:** Upper East Side South, Midtown Center, JFK Airport. On weekends: JFK Airport, East Village, Upper East Side South.
- 🗽 **86% of all trips** begin in Manhattan.
- 🐢 **Slowest hour:** 5 pm to 6 pm with 10.2 mph. Fastest: 5 am to 6 am with 20.6 mph.
- 💵 **Average trip:** 3.5 miles, 17 minutes, $19.67 on the meter.
<!-- findings:end -->

A script writes these numbers, nobody types them, and a test fails when they are out of date.

## 🧹 What was cleaned out

Each row is counted once, under the first rule it breaks:

<!-- cleaning:start -->
<table>
<tr><th width="180" align="left">What happened to the row</th><th width="330" align="left">Rows</th><th width="330" align="left">Share</th></tr>
<tr><td>Kept</td><td>47,488,785</td><td>97.47%</td></tr>
<tr><td>Refund or correction entry</td><td>801,529</td><td>1.65%</td></tr>
<tr><td>No distance and no sign of a trip</td><td>401,540</td><td>0.82%</td></tr>
<tr><td>Longer than 6 hours</td><td>14,844</td><td>0.03%</td></tr>
<tr><td>Average speed above 80 mph</td><td>13,466</td><td>0.03%</td></tr>
<tr><td>Drop-off before pickup</td><td>2,224</td><td>0.00%</td></tr>
<tr><td>Pickup outside the file's month</td><td>214</td><td>0.00%</td></tr>
</table>
<!-- cleaning:end -->

<!-- forecast:start -->
<table>
<tr><th width="210" align="left">Method</th><th width="210" align="left">Whole exam</th><th width="210" align="left">Normal weeks</th><th width="210" align="left">Holiday weeks</th></tr>
<tr><td>Same hour last week</td><td>27.4%</td><td>20.7%</td><td>53.4%</td></tr>
<tr><td>Average of the last 4 weeks</td><td>23.7%</td><td>16.2%</td><td>52.9%</td></tr>
<tr><td>Machine learning</td><td>22.9%</td><td>15.8%</td><td>50.4%</td></tr>
</table>
<!-- forecast:end -->

## 🐞 What the data tried to hide

Some rows are real trips with one broken column. The first version of this project deleted many of them,
and the result was wrong.

<table>
<tr><th width="180" align="left">What it looks like</th><th width="330" align="left">What it really is</th><th width="330" align="left">What happens here</th></tr>
<tr><td>946,000 trips with 0 miles</td><td>real trips, <a href="docs/experiments.md">most of them from 4 pm to 8 pm on working days</a></td><td>kept, only the distance is ignored</td></tr>
<tr><td>2 million flex fares below zero</td><td>app-booked trips, <a href="docs/experiments.md">practically none has a paid twin</a></td><td>kept, only the fare is ignored</td></tr>
<tr><td>Average fare rises in December</td><td><a href="docs/experiments.md">the flex fare column is filled differently</a></td><td>the average uses metered trips only</td></tr>
<tr><td>529,000 trips that end when they begin</td><td>one vendor sends no drop-off time</td><td>kept, only the duration is ignored</td></tr>
<tr><td>A fare of $863,372</td><td>a mistake</td><td>fares above $1,000 are ignored</td></tr>
</table>

The usual one-line filter would have lost 7% of all trips, and 12% in the evening rush. December would
have looked 7.6% busier than November, although it was 0.4% quieter.

## 👣 Rubaiya's Engineering Footprints

The path to this dashboard, with its wrong turns. The [whole page](docs/FOOTPRINTS.md) takes five minutes.

<table>
<tr><th width="280" align="left"></th><th width="560" align="left"></th></tr>
<tr><td>🌱 <b>Curiosity Before Code</b></td><td>Did a taxi with zero miles drive? Mostly yes</td></tr>
<tr><td>🏛️ <b>The Failure Museum</b></td><td>Five real mistakes that all looked fine</td></tr>
<tr><td>🕵️ <b>The Case of the Missing Miles</b></td><td>How one doubtful sentence led to 946,000 trips</td></tr>
<tr><td>💬 <b>Rubaiya Asked, Claude Checked</b></td><td>Four requests that changed the project</td></tr>
</table>

## 🧠 Decisions and their price

<table>
<tr><th width="180" align="left">Decision</th><th width="330" align="left">Why</th><th width="330" align="left">The price</th></tr>
<tr><td>DuckDB reads the raw files directly</td><td>48.7 million rows do not have to fit into memory</td><td>the rules are SQL inside Python</td></tr>
<tr><td>Small summary files in the repository</td><td>the page runs directly after <code>git clone</code></td><td>they are rebuilt when a rule changes</td></tr>
<tr><td>Totals, never averages</td><td>every filter gives a correct average</td><td>more columns</td></tr>
<tr><td>Trips per day</td><td>February is shorter than March</td><td>one more division</td></tr>
</table>

All of them, with the alternatives: [technical decisions](docs/TECHNICAL_DECISIONS.md)

## 🏭 What it has to do with real work

<table>
<tr><th width="280" align="left">In this project</th><th width="560" align="left">In a company</th></tr>
<tr><td>Six rules, and a count for each</td><td>a data quality report</td></tr>
<tr><td>Raw files, clean step, small summary, page</td><td>a data pipeline with a report at its end</td></tr>
<tr><td>A test that compares the README with the data</td><td>numbers in a presentation that are still true next month</td></tr>
<tr><td>Asking what the removed rows have in common</td><td>finding a broken source system</td></tr>
</table>

## 🚧 Limits

The most important limits: only yellow taxis, only 2025, and nobody can count the people who found no
taxi. The totals were not compared with the official monthly reports. The [full list](docs/LIMITATIONS.md)
also says which explanations are only guesses.

## 🧪 Tests

<table>
<tr><th width="280" align="left">Level</th><th width="560" align="left">What it checks</th></tr>
<tr><td>Cleaning</td><td>a few invented trips with answers worked out by hand, one for each rule</td></tr>
<tr><td>Summary</td><td>no trip is lost between the files, and no day of the year is missing</td></tr>
<tr><td>Page</td><td>the dashboard opens, and the filters change the numbers</td></tr>
<tr><td>Documents</td><td>the numbers in this README match the data, and the links work</td></tr>
</table>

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
