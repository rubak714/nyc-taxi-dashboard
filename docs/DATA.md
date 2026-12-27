# 📦 The data

## Where it comes from

<table>
<tr><th width="280" align="left">File</th><th width="560" align="left">Source</th></tr>
<tr><td><code>yellow_tripdata_2025-01</code> to <code>-12.parquet</code></td><td><a href="https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page">TLC trip record data</a>, 830 MB</td></tr>
<tr><td><code>taxi_zone_lookup.csv</code></td><td>the same page, names of the 265 zones</td></tr>
<tr><td><code>taxi_zones.zip</code></td><td>the same page, outlines of the zones</td></tr>
</table>

The records come from the technology companies whose devices run in the taxis. The taxi commission
publishes them two months later and "makes no representations as to the accuracy of these data".

## Columns used from the raw files

<table>
<tr><th width="280" align="left">Raw column</th><th width="560" align="left">Used for</th></tr>
<tr><td><code>tpep_pickup_datetime</code>, <code>tpep_dropoff_datetime</code></td><td>hour, weekday, date, duration</td></tr>
<tr><td><code>PULocationID</code></td><td>pickup zone</td></tr>
<tr><td><code>DOLocationID</code></td><td>proof that a trip without a distance went somewhere</td></tr>
<tr><td><code>trip_distance</code></td><td>average distance and speed</td></tr>
<tr><td><code>fare_amount</code></td><td>average fare, and finding refunds</td></tr>
<tr><td><code>payment_type</code></td><td>0 means flex fare, booked in an app with a price agreed in advance</td></tr>
</table>

Tips, tolls, surcharges and the number of passengers are not used.

## The summary files

**`trips.parquet`**: one row for each month, weekday, hour and pickup zone

<table>
<tr><th width="280" align="left">Column</th><th width="560" align="left">Meaning</th></tr>
<tr><td><code>month</code>, <code>weekday</code>, <code>hour</code>, <code>zone_id</code></td><td>the group. Weekday 1 is Monday</td></tr>
<tr><td><code>trips</code></td><td>all kept trips</td></tr>
<tr><td><code>fare_trips</code>, <code>fare</code></td><td>trips with a reliable fare, and their total in dollars</td></tr>
<tr><td><code>measured_trips</code>, <code>miles</code></td><td>trips with a distance, and their total</td></tr>
<tr><td><code>timed_trips</code>, <code>minutes</code></td><td>trips with a duration, and their total</td></tr>
<tr><td><code>speed_miles</code>, <code>speed_minutes</code></td><td>totals of the trips that have both</td></tr>
</table>

**`daily.parquet`**: trips for each date and borough

**`cleaning.parquet`**: for each month, how many rows were kept or removed, and why

**`zones.parquet`** and **`zones.geojson`**: names and outlines of the zones

## Why totals and not averages

The average of averages is wrong when the groups have different sizes. One trip at 4 am for $40 and
99 trips at noon for $10 have an average of $10.30, not $25. So the files hold totals, and the division
happens last, after the filters.
