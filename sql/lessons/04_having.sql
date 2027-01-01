-- LESSON 4: HAVING
-- Question: Which hours of the day have more than 2.5 million trips in the year?
-- Why it matters: these hours decide if a shift plan is good.
-- In an interview: "WHERE or HAVING?" WHERE removes rows before the piles are made.
-- HAVING removes whole piles after they are counted.

SELECT hour, SUM(trips) AS trips
FROM trips
GROUP BY hour
HAVING SUM(trips) > 2500000   -- WHERE cannot do this, because the sum does not exist yet
ORDER BY hour;
