-- LESSON 9: WITH
-- Question: How much of each month's business begins at the two big airports?
-- Why it matters: airport trips are long, and they depend on flights, not on the city.
-- In an interview: "Why use WITH?" It cuts one hard question into small steps with names.

WITH airport AS (              -- step 1: trips from JFK (132) and LaGuardia (138)
    SELECT month, SUM(trips) AS trips
    FROM trips
    WHERE zone_id IN (132, 138)
    GROUP BY month
),
city AS (                      -- step 2: all trips
    SELECT month, SUM(trips) AS trips
    FROM trips
    GROUP BY month
)
SELECT city.month,             -- step 3: put both next to each other
       airport.trips AS airport_trips,
       ROUND(100.0 * airport.trips / city.trips, 1) AS percent
FROM city
JOIN airport ON airport.month = city.month
ORDER BY city.month;
