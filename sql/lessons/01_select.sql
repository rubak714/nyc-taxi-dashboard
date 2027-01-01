-- LESSON 1: SELECT
-- Question: What does the list of taxi days look like?
-- Why it matters: always look at a table before you ask it a question.
-- In an interview: "Why not SELECT *?" Naming the columns is clearer, and the database reads less.

SELECT date, borough, trips   -- the columns I want to see
FROM daily                    -- the table they come from: one row for each day and borough
ORDER BY date, borough        -- without ORDER BY, the order of the rows is not promised
LIMIT 10;                     -- only the first 10 rows, because a look is enough
