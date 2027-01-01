-- LESSON 5: a fair average
-- Question: How much is on the meter of an average trip in each month?
-- Why it matters: a wrong average price leads to a wrong plan.
-- In an interview: "Can you average averages?" No. A row with 1 trip would count as much as a row
-- with 5,000 trips. So add up everything first, and divide once at the end.

SELECT month,
       ROUND(1.0 * SUM(fare) / SUM(fare_trips), 2) AS fair_average,    -- all dollars / all trips
       ROUND(AVG(1.0 * fare / NULLIF(fare_trips, 0)), 2) AS wrong_average  -- wrong: rows, not trips
FROM trips
-- 1.0 * makes it a decimal number. Some databases cut 7 / 2 down to 3.
-- NULLIF turns 0 into "nothing", because nobody can divide by 0.
GROUP BY month
ORDER BY month;
