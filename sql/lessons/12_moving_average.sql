-- LESSON 12: a window that moves
-- Question: How does the year look without the ups and downs of each week?
-- Why it matters: Sundays are always quieter. The average of 7 days hides that.
-- In an interview: "What is a moving average?" The average of this day and the 6 days before.

WITH days AS (                 -- one row for each day, all boroughs together
    SELECT date, SUM(trips) AS trips
    FROM daily
    GROUP BY date
)
SELECT date, trips,
       ROUND(AVG(trips) OVER (
           ORDER BY date
           ROWS BETWEEN 6 PRECEDING AND CURRENT ROW   -- 7 rows that move along
       ), 0) AS average_of_7_days
FROM days
ORDER BY date;                 -- be careful: the first 6 days have fewer than 7 days to look at
