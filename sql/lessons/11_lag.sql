-- LESSON 11: a window with LAG
-- Question: Is each month better or worse than the month before?
-- Why it matters: "more or less than last time?" is the first question in most business reports.
-- In an interview: "What does LAG do?" It looks back to an earlier row. The first row has nothing
-- before it, so it gets NULL.

WITH months AS (               -- trips for each day, because February has only 28 days
    SELECT EXTRACT(MONTH FROM date) AS month_number,
           1.0 * SUM(trips) / COUNT(DISTINCT date) AS trips_per_day
    FROM daily
    GROUP BY 1
)
SELECT month_number,
       ROUND(trips_per_day, 0) AS trips_per_day,
       ROUND(100.0 * trips_per_day / LAG(trips_per_day) OVER (ORDER BY month_number) - 100, 1)
           AS change_percent   -- 5 means 5% more than the month before
FROM months
ORDER BY month_number;
