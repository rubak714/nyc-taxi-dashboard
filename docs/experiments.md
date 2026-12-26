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
