# 🧪 Experiments

Every cleaning rule is a decision, and a decision can be wrong. These scripts put the rules on trial.
They read the raw files, so run `python -m taxi.download` first. The numbers between the markers are
written by the scripts.

## 1. Does a negative fare mean a refund?

**Tempting answer:** yes, so delete all of them.

A real refund repeats its trip with the sign flipped, so there should be a paid twin.

<!-- refunds:start -->
<table>
<tr><th width="210" align="left">Trips with a negative fare</th><th width="210" align="left">Rows</th><th width="210" align="left">With a matching paid trip</th><th width="210" align="left">Share</th></tr>
<tr><td>All other trips</td><td>801,531</td><td>716,938</td><td>89.4%</td></tr>
<tr><td>App-booked flex fare</td><td>2,047,089</td><td>1,486</td><td>0.1%</td></tr>
</table>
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

<table>
<tr><th width="168" align="left">Pickup hour</th><th width="168" align="left">Lost, Monday to Friday</th><th width="168" align="left">Lost, weekend</th><th width="168" align="left">App-booked per 100 card trips, without the lost ones</th><th width="168" align="left">The same, with them</th></tr>
<tr><td>14:00</td><td>0.5%</td><td>0.4%</td><td>20</td><td>20</td></tr>
<tr><td>15:00</td><td>0.7%</td><td>0.4%</td><td>21</td><td>22</td></tr>
<tr><td>16:00</td><td>46.1%</td><td>0.4%</td><td>12</td><td>23</td></tr>
<tr><td>17:00</td><td>46.8%</td><td>0.4%</td><td>15</td><td>29</td></tr>
<tr><td>18:00</td><td>47.0%</td><td>0.4%</td><td>17</td><td>33</td></tr>
<tr><td>19:00</td><td>34.1%</td><td>0.4%</td><td>21</td><td>32</td></tr>
<tr><td>20:00</td><td>0.4%</td><td>0.4%</td><td>34</td><td>34</td></tr>
<tr><td>21:00</td><td>0.4%</td><td>0.3%</td><td>39</td><td>39</td></tr>
</table>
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
<table>
<tr><th width="168" align="left">Month</th><th width="168" align="left">Flex: average fare</th><th width="168" align="left">Flex: negative fares</th><th width="168" align="left">Flex: average miles</th><th width="168" align="left">Card: average fare</th></tr>
<tr><td>2025-08</td><td>$14.53</td><td>20.5%</td><td>4.2</td><td>$20.32</td></tr>
<tr><td>2025-09</td><td>$17.64</td><td>16.0%</td><td>4.0</td><td>$20.55</td></tr>
<tr><td>2025-10</td><td>$13.12</td><td>25.0%</td><td>4.0</td><td>$20.48</td></tr>
<tr><td>2025-11</td><td>$9.35</td><td>33.9%</td><td>4.0</td><td>$20.16</td></tr>
<tr><td>2025-12</td><td>$27.36</td><td>0.0%</td><td>3.7</td><td>$20.66</td></tr>
</table>
<!-- flex-fares:end -->

**Answer:** no. Only the flex fares jump, although their trips are not longer, and their negative
values disappear. It looks as if the column is filled differently from December on. So the average fare on the dashboard uses
metered trips only.

`python -m experiments.flex_fares`

## 4. Do the limits of 6 hours and 80 mph matter?

<!-- limits:start -->
<table>
<tr><th width="180" align="left">Remove trips that are</th><th width="330" align="left">Rows</th><th width="330" align="left">Share of trips with a fare and a distance</th></tr>
<tr><td>longer than 2 hours</td><td>37,712</td><td>0.084%</td></tr>
<tr><td>longer than 3 hours</td><td>17,316</td><td>0.039%</td></tr>
<tr><td><b>longer than 6 hours</b> (used)</td><td>14,163</td><td>0.032%</td></tr>
<tr><td>longer than 12 hours</td><td>11,892</td><td>0.027%</td></tr>
<tr><td>faster than 50 mph</td><td>27,272</td><td>0.061%</td></tr>
<tr><td>faster than 60 mph</td><td>15,733</td><td>0.035%</td></tr>
<tr><td><b>faster than 80 mph</b> (used)</td><td>12,746</td><td>0.029%</td></tr>
<tr><td>faster than 100 mph</td><td>11,343</td><td>0.025%</td></tr>
</table>
<!-- limits:end -->

**Answer:** hardly. Each limit removes about 3 trips in 10,000, and moving it changes less than one trip
in a thousand. They only stop broken clocks from spoiling the averages.

`python -m experiments.limits`

## 5. What would the usual filter have done?

A common way to clean this data is one line: fare, distance and duration above zero.

<!-- naive-filter:start -->
<table>
<tr><th width="210" align="left">Period</th><th width="210" align="left">Trips kept here</th><th width="210" align="left">Trips the one-line filter keeps</th><th width="210" align="left">Lost</th></tr>
<tr><td>All of 2025</td><td>47,488,785</td><td>44,144,818</td><td>7.0%</td></tr>
<tr><td>November</td><td>4,096,285</td><td>3,641,397</td><td>11.1%</td></tr>
<tr><td>December</td><td>4,216,377</td><td>4,047,315</td><td>4.0%</td></tr>
<tr><td>Monday to Friday, 4 pm to 8 pm</td><td>9,154,468</td><td>8,035,868</td><td>12.2%</td></tr>
<tr><td>Monday to Friday, all other hours</td><td>24,714,256</td><td>23,349,215</td><td>5.5%</td></tr>
</table>

Trips per day from November to December: **-0.4%** with the rules used here, **+7.6%** with the one-line filter.
<!-- naive-filter:end -->

**Answer:** it would have changed the story. The evening rush would look smaller than it is, and
December would look like growth.

`python -m experiments.naive_filter`

## 6. Why not ask the raw data every time?

<!-- speed:start -->
<table>
<tr><th width="180" align="left">Pickups by hour, from</th><th width="330" align="left">Size</th><th width="330" align="left">Time for one chart</th></tr>
<tr><td>Raw trips</td><td>830 MB</td><td>1156 ms</td></tr>
<tr><td>Summary files</td><td>6 MB</td><td>23 ms</td></tr>
</table>
<!-- speed:end -->

**Answer:** the raw files are fast enough for one question. The page asks about ten after every
click, and nobody wants to download the raw files first. Times are the middle of five runs on a
4-core machine.

`python -m experiments.speed`

## 7. Can next week be predicted?

Somebody has to plan today where taxis will be needed next week. The question is always the same: how
many trips will begin in this zone, in this hour, seven days from now?

**Tempting answer:** use machine learning, it is always better.

Three methods took the same exam. They learned from January to October, for the 50 busiest zones. November
and December were the exam.
The number says how far
off a method was, compared with all trips. Smaller is better.

<!-- forecast:start -->
<table>
<tr><th width="210" align="left">Method</th><th width="210" align="left">Whole exam</th><th width="210" align="left">Normal weeks</th><th width="210" align="left">Holiday weeks</th></tr>
<tr><td>Same hour last week</td><td>27.4%</td><td>20.7%</td><td>53.4%</td></tr>
<tr><td>Average of the last 4 weeks</td><td>23.7%</td><td>16.2%</td><td>52.9%</td></tr>
<tr><td>Machine learning</td><td>22.9%</td><td>15.8%</td><td>50.4%</td></tr>
</table>
<!-- forecast:end -->

![Line chart: how far off the three methods were in each week of November and December](diagrams/forecast.svg)

**Answer:** in normal weeks, yes. But machine learning is hardly better than the plain average of the last
four weeks, so the average is the better choice: everybody can check it. In the holiday weeks all three
are far off. The model has never seen a Christmas, because it knows only one year.

I did not improve the model after the exam. That would be like learning the answers by heart. The next
fair step is to let it learn from 2024 as well.

`python -m experiments.forecast`
