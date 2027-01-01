-- LESSON 7: LEFT JOIN
-- Question: Which zones had no pickup in the whole year?
-- Why it matters: a normal JOIN hides what is missing. Often the missing part is the news.
-- In an interview: "JOIN or LEFT JOIN?" JOIN keeps only pairs. LEFT JOIN keeps every row
-- of the left table, and writes NULL ("nothing here") where no partner was found.

SELECT z.zone_id, z.zone, z.borough
FROM zones AS z                                 -- the left table: every zone stays
LEFT JOIN trips AS t ON t.zone_id = z.zone_id
WHERE t.zone_id IS NULL                         -- keep only the zones without a partner
ORDER BY z.zone_id;                             -- it is IS NULL, never = NULL
