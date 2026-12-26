# 🧪 Experiments

Every cleaning rule is a decision, and a decision can be wrong. These scripts put the rules on trial.
They read the raw files, so run `python -m taxi.download` first. The numbers between the markers are
written by the scripts.

## 1. Does a negative fare mean a refund?

**Tempting answer:** yes, so delete all of them.

A real refund repeats its trip with the sign flipped, so there should be a paid twin.

<!-- refunds:start -->
| Trips with a negative fare | Rows | With a matching paid trip | Share |
|---|---:|---:|---:|
| All other trips | 801,531 | 716,938 | 89.4% |
| App-booked flex fare | 2,047,089 | 1,486 | 0.1% |
<!-- refunds:end -->

**Answer:** only for metered trips. About nine in ten have a twin, so the negative row is a correction
and is removed. Negative flex fares have practically no twins. They are normal trips with a strange
number in one column, so they stay and only the fare is ignored.

`python -m experiments.refunds`

## 2. Is a trip without a distance a trip?

**Tempting answer:** no, a taxi that drove zero miles did not drive.

Here "lost" means: distance zero, but at least two minutes long and ended in a different zone.

<!-- missing-distance:start -->
```mermaid
xychart-beta
  title "App-booked trips without a distance, Monday to Friday, in percent"
  x-axis "Pickup hour" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]
  y-axis "Percent" 0 --> 50
  bar [0.3, 0.3, 0.4, 0.4, 0.5, 0.5, 0.4, 0.5, 0.5, 0.5, 0.5, 0.5, 0.4, 0.4, 0.5, 0.7, 46.1, 46.8, 47.0, 34.1, 0.4, 0.4, 0.4, 0.4]
```

| Pickup hour | Lost, Monday to Friday | Lost, weekend | App-booked per 100 card trips, without the lost ones | The same, with them |
|---|---:|---:|---:|---:|
| 14:00 | 0.5% | 0.4% | 20 | 20 |
| 15:00 | 0.7% | 0.4% | 21 | 22 |
| 16:00 | 46.1% | 0.4% | 12 | 23 |
| 17:00 | 46.8% | 0.4% | 15 | 29 |
| 18:00 | 47.0% | 0.4% | 17 | 33 |
| 19:00 | 34.1% | 0.4% | 21 | 32 |
| 20:00 | 0.4% | 0.4% | 34 | 34 |
| 21:00 | 0.4% | 0.3% | 39 | 39 |
<!-- missing-distance:end -->

**Answer:** yes. On working days between 4 pm and 8 pm, about four in ten app-booked trips have lost
their distance. At all other times it is well under one in a hundred. These are exactly the hours of the
weekday rush-hour surcharge, so I suspect the software that writes the records, but the data cannot
prove it. With the lost trips the ratio to card trips changes smoothly. Without them it falls at 4 pm
and jumps back at 8 pm, which no city does.

`python -m experiments.missing_distance`

## 3. Did taxis get more expensive in December?

**Tempting answer:** yes, the average over all trips jumps.

<!-- flex-fares:start -->
| Month | Flex: average fare | Flex: negative fares | Flex: average miles | Card: average fare |
|---|---:|---:|---:|---:|
| 2025-08 | $14.53 | 20.5% | 4.2 | $20.32 |
| 2025-09 | $17.64 | 16.0% | 4.0 | $20.55 |
| 2025-10 | $13.12 | 25.0% | 4.0 | $20.48 |
| 2025-11 | $9.35 | 33.9% | 4.0 | $20.16 |
| 2025-12 | $27.36 | 0.0% | 3.7 | $20.66 |
<!-- flex-fares:end -->

**Answer:** no. Only the flex fares jump, although their trips are not longer, and their negative
values disappear. It looks as if the column is filled differently from December on. So the average fare on the dashboard uses
metered trips only.

`python -m experiments.flex_fares`

## 4. Do the limits of 6 hours and 80 mph matter?

<!-- limits:start -->
| Remove trips that are | Rows | Share of trips with a fare and a distance |
|---|---:|---:|
| longer than 2 hours | 37,712 | 0.084% |
| longer than 3 hours | 17,316 | 0.039% |
| **longer than 6 hours** (used) | 14,163 | 0.032% |
| longer than 12 hours | 11,892 | 0.027% |
| faster than 50 mph | 27,272 | 0.061% |
| faster than 60 mph | 15,733 | 0.035% |
| **faster than 80 mph** (used) | 12,746 | 0.029% |
| faster than 100 mph | 11,343 | 0.025% |
<!-- limits:end -->

**Answer:** hardly. Each limit removes about 3 trips in 10,000, and moving it changes less than one trip
in a thousand. They only stop broken clocks from spoiling the averages.

`python -m experiments.limits`

## 5. What would the usual filter have done?

A common way to clean this data is one line: fare, distance and duration above zero.

<!-- naive-filter:start -->
| Period | Trips kept here | Trips the one-line filter keeps | Lost |
|---|---:|---:|---:|
| All of 2025 | 47,488,785 | 44,144,818 | 7.0% |
| November | 4,096,285 | 3,641,397 | 11.1% |
| December | 4,216,377 | 4,047,315 | 4.0% |
| Monday to Friday, 4 pm to 8 pm | 9,154,468 | 8,035,868 | 12.2% |
| Monday to Friday, all other hours | 24,714,256 | 23,349,215 | 5.5% |

Trips per day from November to December: **-0.4%** with the rules used here, **+7.6%** with the one-line filter.
<!-- naive-filter:end -->

**Answer:** it would have changed the story. The evening rush would look smaller than it is, and
December would look like growth.

`python -m experiments.naive_filter`

## 6. Why not ask the raw data every time?

<!-- speed:start -->
| Pickups by hour, from | Size | Time for one chart |
|---|---:|---:|
| Raw trips | 830 MB | 1156 ms |
| Summary files | 6 MB | 23 ms |
<!-- speed:end -->

**Answer:** the raw files are fast enough for one question. The page asks about ten after every
click, and nobody wants to download the raw files first. Times are the middle of five runs on a
4-core machine.

`python -m experiments.speed`
