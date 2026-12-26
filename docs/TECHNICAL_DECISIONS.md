# 🧠 Technical decisions

| Decision | The other way | Because | What it costs |
|---|---|---|---|
| **DuckDB** reads the Parquet files | load them with pandas | 48.7 million rows would hardly fit into the memory of a laptop. DuckDB reads only the needed columns | the cleaning rules are SQL inside Python text |
| **Small summary files in the repository** | download on first start | the page runs directly after `git clone` | they have to be rebuilt when a rule changes. A [test](../tests/test_documents.py) notices a forgotten README |
| **Store totals** | store averages | every combination of filters can be calculated correctly | more columns |
| **Trips per day** | trips per month | February has 28 days, and a year has 52 Mondays but 53 Wednesdays | one more division |
| **Keep a trip with one broken column** | delete the row | [deleting changed the result](experiments.md) | every average needs its own count |
| **First broken rule counts** | count every broken rule | raw rows = kept + removed, and that can be checked | a row with two problems shows only one |
| **Streamlit** | a separate web frontend | one language for everything | less control over the layout |
| **Zone outlines simplified to 150 feet** | the original outlines | 135 kB instead of 1.6 MB | tiny gaps between zones when zoomed in |

One decision was wrong at first: rows without a distance were deleted. The
[second experiment](experiments.md) showed that most of them were real trips.
