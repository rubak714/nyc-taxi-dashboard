# 🔁 Check it yourself

Nobody has to believe this repository. Each step says what should appear, so a different result is
easy to notice.

<table>
<tr><th width="180" align="left">Number</th><th width="330" align="left">Step</th><th width="330" align="left">What should happen</th></tr>
<tr><td>1</td><td><code>streamlit run app.py</code></td><td>the page opens and says 47.5M trips</td></tr>
<tr><td>2</td><td>choose only Sat and Sun</td><td>the busiest zones start with JFK Airport and East Village</td></tr>
<tr><td>3</td><td>choose the borough Brooklyn as well</td><td>the busiest hour is 12 to 1 am, and the map shows only Brooklyn</td></tr>
<tr><td>4</td><td><code>pip install -r requirements-dev.txt</code>, then <code>pytest</code></td><td>every test passes</td></tr>
<tr><td>5</td><td><code>python -m taxi.download</code>, then <code>python -m taxi.build</code></td><td>48,722,602 raw rows, 97.468% kept</td></tr>
<tr><td>6</td><td><code>git status --short</code></td><td>nothing, because the rebuild gives exactly the same files</td></tr>
<tr><td>7</td><td><code>python -m experiments.refunds</code></td><td>89.4% and 0.1%</td></tr>
<tr><td>8</td><td>change the 80 mph in <code>taxi/build.py</code> to 60 and build again</td><td>about 3,000 more rows are removed, and <code>pytest</code> complains about the README</td></tr>
</table>

Step 8 is the interesting one. A project is only understood when it can be broken on purpose and
repaired again: `git checkout taxi data` brings everything back.

## My own runs

I add my runs here with a date and a screenshot after I have done them on my own computer. There is no
entry yet, and no AI assistant may write one for me.
