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
