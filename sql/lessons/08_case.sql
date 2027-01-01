-- LESSON 8: CASE
-- Question: How are the trips spread over the parts of the day?
-- Why it matters: people plan in shifts, not in 24 single hours.
-- In an interview: "What is CASE?" It is an if-then. The first line that is true wins.

SELECT CASE
         WHEN hour < 6 THEN '1 night'        -- 0 to 5
         WHEN hour < 12 THEN '2 morning'     -- 6 to 11, because 0 to 5 are already gone
         WHEN hour < 18 THEN '3 afternoon'
         ELSE '4 evening'                    -- everything that is left
       END AS part_of_day,
       SUM(trips) AS trips
FROM trips
GROUP BY 1       -- 1 means the first column, so the long CASE is not written twice
ORDER BY 1;
