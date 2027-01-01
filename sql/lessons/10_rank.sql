-- LESSON 10: a window with ROW_NUMBER
-- Question: What are the 3 busiest zones in each borough?
-- Why it matters: one top 10 for the whole city shows almost only Manhattan.
-- In an interview: "GROUP BY or a window?" GROUP BY squeezes a pile into one row.
-- A window looks at the pile, but every row stays.

WITH zone_totals AS (          -- step 1: one row for each zone
    SELECT z.borough, z.zone, SUM(t.trips) AS trips
    FROM trips AS t
    JOIN zones AS z ON z.zone_id = t.zone_id
    WHERE z.zone_id < 264      -- 264 and 265 mean "unknown" and "outside of New York"
    GROUP BY z.zone_id, z.borough, z.zone
),
ranked AS (                    -- step 2: give every zone its place in its own borough
    SELECT borough, zone, trips,
           ROW_NUMBER() OVER (
               PARTITION BY borough   -- start again with 1 in every borough
               ORDER BY trips DESC    -- the busiest zone gets number 1
           ) AS place
    FROM zone_totals
)
SELECT borough, place, zone, trips    -- step 3: the place exists now, so WHERE can use it
FROM ranked
WHERE place <= 3
ORDER BY borough, place;
