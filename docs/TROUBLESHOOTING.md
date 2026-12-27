# 🛟 Troubleshooting

<table>
<tr><th width="180" align="left">What you see</th><th width="330" align="left">Likely cause</th><th width="330" align="left">What helps</th></tr>
<tr><td><code>streamlit: command not found</code></td><td>the virtual environment is not active</td><td><code>source .venv/bin/activate</code>, on Windows <code>.venv\Scripts\activate</code></td></tr>
<tr><td><code>No module named taxi</code> or <code>experiments</code></td><td>started from another folder</td><td><code>cd nyc-taxi-dashboard</code>, and use <code>python -m taxi.build</code>, not <code>python taxi/build.py</code></td></tr>
<tr><td>"No summary data yet" on the page</td><td><code>data/summary</code> is missing</td><td><code>git checkout data/summary</code>, or download and build</td></tr>
<tr><td><code>Port 8501 is already in use</code></td><td>the page is already running somewhere</td><td>open <a href="http://localhost:8501">http://localhost:8501</a>, or add <code>--server.port 8502</code></td></tr>
<tr><td><code>HTTP Error 403</code> during the download</td><td>that month is not published yet</td><td>choose earlier months with <code>--months</code></td></tr>
<tr><td><code>No files found that match the pattern</code></td><td>the raw files are not downloaded</td><td><code>python -m taxi.download</code></td></tr>
<tr><td>The download stopped in the middle</td><td>network problem</td><td>start it again. Finished files are kept, half files are not</td></tr>
<tr><td>Old numbers after a rebuild</td><td>the page keeps the summary in memory</td><td>restart Streamlit</td></tr>
<tr><td>The test for the README fails</td><td>a rule changed, but the README did not</td><td><code>python -m experiments.results</code></td></tr>
</table>
