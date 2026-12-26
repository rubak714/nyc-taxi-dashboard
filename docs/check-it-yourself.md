# 🔁 Check it yourself

Nobody has to believe this repository. Each step says what should appear, so a different result is
easy to notice.

| | Step | What should happen |
|---|---|---|
| 1 | `streamlit run app.py` | the page opens and says 47.5M trips |
| 2 | choose only Sat and Sun | the busiest zones start with JFK Airport and East Village |
| 3 | choose the borough Brooklyn as well | the busiest hour is 12 to 1 am, and the map shows only Brooklyn |
| 4 | `pip install -r requirements-dev.txt`, then `pytest` | every test passes |
| 5 | `python -m taxi.download`, then `python -m taxi.build` | 48,722,602 raw rows, 97.468% kept |
| 6 | `git status --short` | nothing, because the rebuild gives exactly the same files |
| 7 | `python -m experiments.refunds` | 89.4% and 0.1% |
| 8 | change the 80 mph in `taxi/build.py` to 60 and build again | about 3,000 more rows are removed, and `pytest` complains about the README |

Step 8 is the interesting one. A project is only understood when it can be broken on purpose and
repaired again: `git checkout taxi data` brings everything back.

## My own runs

I add my runs here with a date and a screenshot after I have done them on my own computer. There is no
entry yet, and no AI assistant may write one for me.
