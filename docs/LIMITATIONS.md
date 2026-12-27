# 🚧 Known limits

## What the data cannot show

- Only yellow taxis. Uber, Lyft and green cabs are not included, so this is not "traffic in New York".
- Only trips that happened. Nobody recorded the people who waited and found no taxi.
- Only the zone of a pickup, not the street.
- 86% of the pickups are in Manhattan. For Staten Island the numbers are so small that a few trips
  change a chart.

## What the cleaning cannot prove

- Why the distance is missing between 4 pm and 8 pm is a guess. That it is missing is measured.
- Why the flex fare changes in December is unknown too. It may be a repair in the source.
- A trip without a distance is kept when it lasted two minutes and ended in another zone. Short real
  trips inside one zone are removed with the broken ones.
- The numbers were not compared with the official monthly reports of the taxi commission. Its website
  did not allow the automatic download.
- The clock change in spring and autumn is not corrected. On 2 November, 1,431 trips seem to end
  before they begin, because the hour from 1 am to 2 am happens twice. They are removed.

## What the page cannot do

- It shows 2025 only. Other years can be downloaded with `--year`, but were not tested.
- It shows no forecast. The [test of a forecast](experiments.md) covers the 50 busiest zones only, learned
  from one single year, and fails on holidays.
- No automatic update when new months are published.
- The map shows where trips begin, not where they go.
- It was tested in Chrome, on a computer and at the width of a phone.
