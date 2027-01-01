# Changelog

## 1 January 2027

### Added
- A SQL course with the taxi data: 12 lessons, 10 open questions, and a checker that gives hints

## 27 December 2026

### Added
- A test of a forecast: machine learning against two simple rules, for the 50 busiest zones
- README parts about the real problem, and an explanation for a 10-year-old

### Changed
- The README follows the same order as my other projects, in simpler words
- All tables have the same width, and the badges are files in the repository

## 26 December 2026

### Fixed
- About 946,000 real trips were deleted because their distance was missing. They are kept now, and the
  evening rush is higher than before: 9,276 instead of 8,517 trips between 6 pm and 7 pm.
- The average fare no longer includes flex fares, because their meaning changes in December.
- The speed is calculated only from trips that have both a distance and a duration.
- Every rebuild gives exactly the same files.
- Quiet zones show 0.4 trips per day instead of 0.

### Added
- Map of all pickup zones, weekdays, speed, fares and every single day
- Six experiments that put the cleaning rules on trial
- Numbers in the README are written by a script and checked by a test

## 25 December 2026

- First version: all of 2025, five views, filters for month, weekday and borough
