-- LESSON 2: WHERE
-- Question: On which days did Manhattan have more than 150,000 trips?
-- Why it matters: these are the days on which a taxi company needs every driver.
-- In an interview: "What does WHERE do?" It decides for each row: stay or go.

SELECT date, trips
FROM daily
WHERE borough = 'Manhattan'   -- text stands in single quotes
  AND trips > 150000          -- AND means that both things must be true
ORDER BY trips DESC;          -- DESC puts the biggest number first
