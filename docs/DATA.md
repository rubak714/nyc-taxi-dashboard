# 📦 The data

## Where it comes from

| File | Source |
|---|---|
| `yellow_tripdata_2025-01` to `-12.parquet` | [TLC trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), 830 MB |
| `taxi_zone_lookup.csv` | the same page, names of the 265 zones |
| `taxi_zones.zip` | the same page, outlines of the zones |

The records come from the technology companies whose devices run in the taxis. The taxi commission
publishes them two months later and "makes no representations as to the accuracy of these data".

## Columns used from the raw files

| Raw column | Used for |
|---|---|
| `tpep_pickup_datetime`, `tpep_dropoff_datetime` | hour, weekday, date, duration |
| `PULocationID` | pickup zone |
| `DOLocationID` | proof that a trip without a distance went somewhere |
| `trip_distance` | average distance and speed |
| `fare_amount` | average fare, and finding refunds |
| `payment_type` | 0 means flex fare, booked in an app with a price agreed in advance |

Tips, tolls, surcharges and the number of passengers are not used.

## The summary files

**`trips.parquet`**: one row for each month, weekday, hour and pickup zone

| Column | Meaning |
|---|---|
| `month`, `weekday`, `hour`, `zone_id` | the group. Weekday 1 is Monday |
| `trips` | all kept trips |
| `fare_trips`, `fare` | trips with a reliable fare, and their total in dollars |
| `measured_trips`, `miles` | trips with a distance, and their total |
| `timed_trips`, `minutes` | trips with a duration, and their total |
| `speed_miles`, `speed_minutes` | totals of the trips that have both |

**`daily.parquet`**: trips for each date and borough

**`cleaning.parquet`**: for each month, how many rows were kept or removed, and why

**`zones.parquet`** and **`zones.geojson`**: names and outlines of the zones

## Why totals and not averages

The average of averages is wrong when the groups have different sizes. One trip at 4 am for $40 and
99 trips at noon for $10 have an average of $10.30, not $25. So the files hold totals, and the division
happens last, after the filters.
