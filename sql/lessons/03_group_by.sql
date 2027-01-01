-- LESSON 3: GROUP BY
-- Question: How many trips began in each borough in the whole year?
-- Why it matters: it shows where the business is, in one small table.
-- In an interview: "What does GROUP BY do?" It makes one pile for each borough and counts it.

SELECT borough,
       COUNT(*) AS days_with_trips,   -- COUNT(*) counts the rows in the pile, here the days
       SUM(trips) AS trips            -- SUM adds the numbers in the pile
FROM daily
GROUP BY borough                      -- one pile for each borough
ORDER BY trips DESC;
