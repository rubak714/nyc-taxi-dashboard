# 🧠 Technical decisions

<table>
<tr><th width="210" align="left">Decision</th><th width="210" align="left">The other way</th><th width="210" align="left">Because</th><th width="210" align="left">What it costs</th></tr>
<tr><td><b>DuckDB</b> reads the Parquet files</td><td>load them with pandas</td><td>48.7 million rows would hardly fit into the memory of a laptop. DuckDB reads only the needed columns</td><td>the cleaning rules are SQL inside Python text</td></tr>
<tr><td><b>Small summary files in the repository</b></td><td>download on first start</td><td>the page runs directly after <code>git clone</code></td><td>they have to be rebuilt when a rule changes. A <a href="../tests/test_documents.py">test</a> notices a forgotten README</td></tr>
<tr><td><b>Store totals</b></td><td>store averages</td><td>every combination of filters can be calculated correctly</td><td>more columns</td></tr>
<tr><td><b>Trips per day</b></td><td>trips per month</td><td>February has 28 days, and a year has 52 Mondays but 53 Wednesdays</td><td>one more division</td></tr>
<tr><td><b>Keep a trip with one broken column</b></td><td>delete the row</td><td><a href="experiments.md">deleting changed the result</a></td><td>every average needs its own count</td></tr>
<tr><td><b>First broken rule counts</b></td><td>count every broken rule</td><td>raw rows = kept + removed, and that can be checked</td><td>a row with two problems shows only one</td></tr>
<tr><td><b>Streamlit</b></td><td>a separate web frontend</td><td>one language for everything</td><td>less control over the layout</td></tr>
<tr><td><b>Zone outlines simplified to 150 feet</b></td><td>the original outlines</td><td>135 kB instead of 1.6 MB</td><td>tiny gaps between zones when zoomed in</td></tr>
</table>

One decision was wrong at first: rows without a distance were deleted. The
[second experiment](experiments.md) showed that most of them were real trips.
