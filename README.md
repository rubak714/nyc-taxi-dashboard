# 🚕 NYC Taxi Dashboard

**This project shows when and where New York needs its yellow taxis, and finds the mistakes in the data that would
give a wrong answer.**

[![CI](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/nyc-taxi-dashboard/actions/workflows/ci.yml)
![Python 3.13](docs/badges/python.svg)
![Data: DuckDB and SQL](docs/badges/duckdb.svg)
![Page: Streamlit](docs/badges/streamlit.svg)
![Charts: Altair](docs/badges/altair.svg)
![Forecast: scikit-learn](docs/badges/ml.svg)
![Real trips: 48.7 million rows](docs/badges/rows.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![The dashboard: headline numbers, pickups by hour, by weekday, and the average speed](docs/screenshots/dashboard.png)

> [!IMPORTANT]
> **The data is real:** 48.7 million taxi records from 2025, published by the city. An AI assistant wrote most of this
> project, and I say [exactly which parts](docs/AI_ASSISTANCE.md).

## 🌍 The real problem, and who it helps

A taxi without a passenger earns nothing. A person without a taxi waits in the rain. Both happen when the taxis are in
the wrong place at the wrong time.

The city publishes every trip, so the answer is in the data. But the data has mistakes in it. If nobody notices them, a
company makes a plan from wrong numbers.

These people have the problem, and this is how the project could help them:

<table>
<tr><th width="280" align="left">Who</th><th width="560" align="left">What gets easier</th></tr>
<tr><td>Taxi or delivery company</td><td>They see which hours and places are busy, and can send drivers there.</td></tr>
<tr><td>City planner</td><td>They see where taxis are slow, at what time, and how the year changes.</td></tr>
<tr><td>Data team in any company</td><td>They see how to find broken data before it reaches a report.</td></tr>
</table>

**The business value:** plan with numbers that somebody has checked. I have not tested this in a real company, so I do
not promise any savings.

## 🧒 How I would explain it to a 10-year-old

Imagine you sell ice cream from a bike. Where do you go, and when? You want to be where many people want ice cream.

So you write a list. Every time you sell an ice cream, you write down the time and the place. After one year you look at
your list. Now you know: **Saturday is good. The park is good. Early morning is bad.**

My project does this with taxis. The list is very, very long. It has 48 million lines. The computer reads it and paints
a map. Dark places had many taxi rides. Light places had only a few.

But some lines on the list are wrong. One line says: "This ride was 0 miles long." Was there no ride? Look
again. The taxi drove for 17 minutes, and it stopped in a different place. So there **was** a ride. Somebody only forgot to write
down the miles.

If you throw this line away, you lose a real ride. So the project keeps it.

**That is the rule: look first, then throw away.**

## 🎨 What it does

You choose the months, the days and the part of the city. All pictures change with your choice.

The map shows where the rides begin:

![Map of the pickup zones next to a ranking of the 15 busiest zones](docs/screenshots/places.png)

And this is the whole year, month by month and day by day. The quietest day is Christmas:

![Trips and fares for each month, and the trips of every single day](docs/screenshots/year.png)

<details>
<summary>🌉 The same page for weekends in Brooklyn, where the busiest hour is midnight</summary>

![The dashboard with only Saturday, Sunday and Brooklyn selected](docs/screenshots/brooklyn-weekend.png)

</details>

## 🧩 How it works

![Block diagram: raw trips are cleaned with DuckDB, summarised, queried and shown with Streamlit. Six questions decide whether a row is a trip, and three broken columns are ignored without losing the trip](docs/diagrams/how-it-works.svg)

The same way in words, step by step:

<table>
<tr><th width="280" align="left">Step</th><th width="560" align="left">What happens</th></tr>
<tr><td>1. Load</td><td>It downloads 12 files, one for each month.</td></tr>
<tr><td>2. Check</td><td>Every line has to answer six questions. A wrong answer removes the line, and the line is counted.</td></tr>
<tr><td>3. Add up</td><td>48 million lines become a few small files. This takes about 5 seconds.</td></tr>
<tr><td>4. Ask</td><td>Every picture has one short SQL question.</td></tr>
<tr><td>5. Show</td><td>The page draws the answers. You can always open the numbers behind a picture.</td></tr>
</table>

More pictures: [architecture](docs/ARCHITECTURE.md). Every file and column: [the data](docs/DATA.md). Why it is built
this way, and what each choice costs: [decisions](docs/TECHNICAL_DECISIONS.md)

## 📊 Results

### When and where taxis are busy

A script writes these numbers, and a test fails when they are old:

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

### Which lines were removed

Each line is counted once, under the first question it fails:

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

### What the data tried to hide

These lines look wrong, but they are real rides with one broken number. The project keeps the ride and ignores only that number:

<table>
<tr><th width="180" align="left">What it looks like</th><th width="330" align="left">What it really is</th><th width="330" align="left">How you can tell</th></tr>
<tr><td>946,000 rides with 0 miles</td><td>Real rides. Most of them are from 4 pm to 8 pm on working days.</td><td>They last 17 minutes and end <a href="docs/experiments.md">in another place</a>.</td></tr>
<tr><td>2 million prices below zero</td><td>Rides booked in an app. They are not refunds.</td><td>A refund has a paid twin. <a href="docs/experiments.md">These have none</a>.</td></tr>
<tr><td>Rides get expensive in December</td><td>The price column is filled in a new way.</td><td>The rides are <a href="docs/experiments.md">not longer than before</a>.</td></tr>
<tr><td>529,000 rides that take 0 seconds</td><td>One company does not send the end time.</td><td>All of its rides look like this.</td></tr>
</table>

The usual quick cleaning would lose 7 of 100 rides, and 12 of 100 in the evening rush. The first version of this project
made a part of this mistake too: [the case of the missing miles](docs/FOOTPRINTS.md#%EF%B8%8F-the-case-of-the-missing-miles)

### Can next week be predicted?

One test compares machine learning with two simple rules. The number says how far off each one was. Smaller is better:

<!-- forecast:start -->
<table>
<tr><th width="210" align="left">Method</th><th width="210" align="left">Whole exam</th><th width="210" align="left">Normal weeks</th><th width="210" align="left">Holiday weeks</th></tr>
<tr><td>Same hour last week</td><td>27.4%</td><td>20.7%</td><td>53.4%</td></tr>
<tr><td>Average of the last 4 weeks</td><td>23.7%</td><td>16.2%</td><td>52.9%</td></tr>
<tr><td>Machine learning</td><td>22.9%</td><td>15.8%</td><td>50.4%</td></tr>
</table>
<!-- forecast:end -->

**Machine learning wins, but only by a little.** So I would use the simple average, because everybody can check it. At
Thanksgiving and Christmas all three are far off. The program has seen only one year, and no Christmas before.

![Line chart: how far off the three methods were in each week of November and December](docs/diagrams/forecast.svg)

**Be careful with these results.** They show only yellow taxis and only 2025. Nobody wrote down the people who found no
taxi. All limits: [known limits](docs/LIMITATIONS.md)

### 🧾 Do the totals agree?

The dashboard counts trips in small groups. This check adds the groups up again and compares them with the cleaning
summary. Choose January 2025 and open **Reconcile kept trips against the dashboard** under **What was cleaned out**.
You can download the table as a CSV file. Two of the 12 months:

<table>
<tr><th width="210" align="left">Month</th><th width="210" align="left">Kept trips</th><th width="210" align="left">Dashboard trips</th><th width="210" align="left">Difference</th></tr>
<tr><td>2025-01</td><td>3,385,363</td><td>3,385,363</td><td>0</td></tr>
<tr><td>2025-02</td><td>3,494,034</td><td>3,494,034</td><td>0</td></tr>
</table>

The difference is 0 in all 12 months. More than 0 would mean that groups are missing, less than 0 that something was
counted twice. The check cannot find a mistake that is in both summaries.

## 🛠️ Tools I used, and why

Each tool has one clear job:

<table>
<tr><th width="280" align="left">Tool</th><th width="560" align="left">Why this one</th></tr>
<tr><td>DuckDB and SQL</td><td>It reads 48 million lines on a normal laptop, without a server.</td></tr>
<tr><td>Parquet</td><td>A file format that keeps big tables small. The city uses it too.</td></tr>
<tr><td>Streamlit</td><td>It makes a web page from Python, so I need only one language.</td></tr>
<tr><td>Altair</td><td>It draws the charts and the map.</td></tr>
<tr><td>scikit-learn</td><td>It trains the program that tries to predict next week.</td></tr>
<tr><td>pytest and GitHub Actions</td><td>Every change is tested on Linux and Windows.</td></tr>
</table>

## 🚀 Try it yourself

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

## 🌱 What I learned, and my proof

The most important lessons from this project:

- **Look at the lines you remove.** The most interesting rides were in the bin.
- **A jump is a question.** First ask if the measuring has changed.
- **Try the simple way first.** Machine learning has to beat it, and sometimes it hardly does.

The whole way, with all wrong turns: [Rubaiya's Engineering Footprints](docs/FOOTPRINTS.md)

### 🎓 Learn SQL with the same data

The folder [sql](sql/README.md) is a small SQL course: 12 lessons, from the first `SELECT` to window functions. Each one
answers a real question, such as "Is this month better than the last one?"

![The database reads FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT](docs/diagrams/sql-order.svg)

Then come 10 open questions for me, with hints and a checker. I have not answered one yet.

### My proof

My own runs and screenshots go into [check it yourself](docs/check-it-yourself.md#my-own-runs). There is no
entry yet.

## 🚧 What is left

These steps are still open:

<table>
<tr><th width="280" align="left">Step</th><th width="560" align="left">Why it matters</th></tr>
<tr><td>The 10 <a href="sql/README.md">SQL questions</a></td><td>They show that I can ask the data myself, without a helper.</td></tr>
<tr><td>My own runs with screenshots</td><td>They show that I can use and explain the project myself.</td></tr>
<tr><td>Learn from 2024 too</td><td>Then the program has seen one Christmas before the exam.</td></tr>
<tr><td>Compare with the official monthly reports</td><td>It would find a mistake that all my own checks share.</td></tr>
</table>

<details>
<summary>📁 Folders in this repository</summary>

```
app.py            the page
taxi/             download, cleaning, queries, charts, zone shapes
data/summary/     the small files the page reads
experiments/      the cleaning rules on trial, the forecast, and the script for the results
sql/              12 lessons, 10 open questions, and the checker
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

## 🙋 Who did what

I am Rubaiya. I have a Master's degree in IT and I live in Germany. This is who did what:

<table>
<tr><th width="280" align="left">Who</th><th width="560" align="left">What</th></tr>
<tr><td>Rubaiya</td><td>Chose the project, asked for more than the basic version, and set the rules for honesty and simple language. My own review and my own runs are still open.</td></tr>
<tr><td>Claude, an AI assistant</td><td>Designed and wrote the code, the tests, the experiments, the SQL course and the first version of all texts. Found the mistakes in the data.</td></tr>
<tr><td>Codex, an AI tool from OpenAI</td><td>Added the check of the monthly totals and its tests.</td></tr>
</table>

What I have reviewed myself is written in [AI assistance](docs/AI_ASSISTANCE.md). Thank you, Claude.
