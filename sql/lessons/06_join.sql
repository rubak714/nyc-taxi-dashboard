-- LESSON 6: JOIN
-- Question: What are the names of the 10 busiest pickup zones?
-- Why it matters: "zone 237" helps nobody. "Upper East Side South" tells a driver where to go.
-- In an interview: "What is a JOIN?" It connects two tables by a column that both have.

SELECT z.zone, z.borough, SUM(t.trips) AS trips
FROM trips AS t                            -- t and z are short names for the tables
JOIN zones AS z ON z.zone_id = t.zone_id   -- the rule: the same zone number in both tables
GROUP BY z.zone_id, z.zone, z.borough      -- zone_id too, because two zones can have the same name
ORDER BY SUM(t.trips) DESC
LIMIT 10;
