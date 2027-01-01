# 🎓 Learn SQL with real taxi trips

Many jobs in data and AI ask for SQL. This course uses the data of this project, so every query answers a question that a
taxi company could really ask.

There are 12 lessons and 10 questions. A lesson shows a finished query, and every line has a comment that says why it is
there. A question has only a hint. The answers are my part, and I write them myself.

## 🧒 What is SQL?

Think of a big box of cards. On each card is one place, one hour, and how many taxis started there.

You ask a helper: "Take only the cards from Saturday. Make one pile for each place. Count the piles. Show me the biggest
pile first."

**SQL is the language for talking to this helper.** You say what you want. You do not say how to do it.

## 🗂️ The three tables

![The tables trips, zones and daily. The column zone_id connects trips and zones](../docs/diagrams/sql-tables.svg)

All columns are explained in [the data](../docs/DATA.md).

## 🔢 The one picture to remember

![The database reads FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT](../docs/diagrams/sql-order.svg)

## 🚀 How to use it

After the [normal installation](../README.md#-try-it-yourself):

```bash
python -m sql                 # the list, and which questions are still open
python -m sql learn 1         # lesson 1 with its result
python -m sql check 1         # is my answer to question 1 right?
```

1. Read a lesson and run it.
2. Change one small thing, for example `> 150000` to `> 100000`. Guess the result first, then run it again.
3. Open a question in [my_answers](my_answers), write the query under the comments, and check it.
4. Write one sentence about what the answer means.

The checker never shows the solution. It gives one hint at a time, for example: "all rows are right, only the order is
not."

## 📚 The lessons

Each one needs only the lessons before it:

<table>
<tr><th width="280" align="left">Lesson</th><th width="560" align="left">The question it answers</th></tr>
<tr><td><a href="lessons/01_select.sql">1. SELECT, FROM, ORDER BY, LIMIT</a></td><td>What does the list of taxi days look like?</td></tr>
<tr><td><a href="lessons/02_where.sql">2. WHERE, AND</a></td><td>On which days did Manhattan have more than 150,000 trips?</td></tr>
<tr><td><a href="lessons/03_group_by.sql">3. GROUP BY, COUNT, SUM</a></td><td>How many trips began in each borough in the whole year?</td></tr>
<tr><td><a href="lessons/04_having.sql">4. HAVING</a></td><td>Which hours of the day have more than 2.5 million trips in the year?</td></tr>
<tr><td><a href="lessons/05_fair_average.sql">5. a fair average, ROUND, NULLIF</a></td><td>How much is on the meter of an average trip in each month?</td></tr>
<tr><td><a href="lessons/06_join.sql">6. JOIN</a></td><td>What are the names of the 10 busiest pickup zones?</td></tr>
<tr><td><a href="lessons/07_left_join.sql">7. LEFT JOIN, NULL</a></td><td>Which zones had no pickup in the whole year?</td></tr>
<tr><td><a href="lessons/08_case.sql">8. CASE</a></td><td>How are the trips spread over the parts of the day?</td></tr>
<tr><td><a href="lessons/09_with.sql">9. WITH</a></td><td>How much of each month's business begins at the two big airports?</td></tr>
<tr><td><a href="lessons/10_rank.sql">10. a window: ROW_NUMBER</a></td><td>What are the 3 busiest zones in each borough?</td></tr>
<tr><td><a href="lessons/11_lag.sql">11. a window: LAG</a></td><td>Is each month better or worse than the month before?</td></tr>
<tr><td><a href="lessons/12_moving_average.sql">12. a window that moves</a></td><td>How does the year look without the ups and downs of each week?</td></tr>
</table>

## ✍️ The questions

These are for me. All of them are still open:

<table>
<tr><th width="280" align="left">Question</th><th width="560" align="left">What I have to find out</th></tr>
<tr><td><a href="my_answers/01_quiet_days.sql">Question 1</a></td><td>On which days did Manhattan have fewer than 70,000 trips?</td></tr>
<tr><td><a href="my_answers/02_trips_per_month.sql">Question 2</a></td><td>How many trips were there in each month?</td></tr>
<tr><td><a href="my_answers/03_million_zones.sql">Question 3</a></td><td>Which zones had more than 1 million trips in the year?</td></tr>
<tr><td><a href="my_answers/04_speed.sql">Question 4</a></td><td>How fast is a taxi in each hour of the day, in miles per hour?</td></tr>
<tr><td><a href="my_answers/05_weekend_zones.sql">Question 5</a></td><td>What are the 10 busiest zones on Saturdays and Sundays together?</td></tr>
<tr><td><a href="my_answers/06_silent_at_night.sql">Question 6</a></td><td>Which zones in Staten Island had no pickup at all between 3 am and 4 am (hour 3)?</td></tr>
<tr><td><a href="my_answers/07_weekend_share.sql">Question 7</a></td><td>What percent of its trips does each borough have on Saturday and Sunday?</td></tr>
<tr><td><a href="my_answers/08_best_hour.sql">Question 8</a></td><td>What is the busiest hour in each borough?</td></tr>
<tr><td><a href="my_answers/09_lost_days.sql">Question 9</a></td><td>Which 5 days lost the most trips compared with the same weekday one week before?</td></tr>
<tr><td><a href="my_answers/10_where_to_wait.sql">Question 10</a></td><td>For each hour of the day: which zone is the busiest, and what percent of all trips in this hour begin there?</td></tr>
</table>

## 🔎 Good to know

- Every lesson gives the same result in DuckDB and in PostgreSQL 16. Claude ran all of them in both on 1 January 2027.
- Lesson 5 is the most useful trap. The wrong average says $28.85 for January, the fair one says $17.93.
- Not in this course yet: changing data (INSERT, UPDATE), building tables, and making slow queries fast.

Claude, an AI assistant, wrote the lessons, the questions, the hints and the checker.
