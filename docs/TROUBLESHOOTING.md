# 🛟 Troubleshooting

| What you see | Likely cause | What helps |
|---|---|---|
| `streamlit: command not found` | the virtual environment is not active | `source .venv/bin/activate`, on Windows `.venv\Scripts\activate` |
| `No module named taxi` or `experiments` | started from another folder | `cd nyc-taxi-dashboard`, and use `python -m taxi.build`, not `python taxi/build.py` |
| "No summary data yet" on the page | `data/summary` is missing | `git checkout data/summary`, or download and build |
| `Port 8501 is already in use` | the page is already running somewhere | open <http://localhost:8501>, or add `--server.port 8502` |
| `HTTP Error 403` during the download | that month is not published yet | choose earlier months with `--months` |
| `No files found that match the pattern` | the raw files are not downloaded | `python -m taxi.download` |
| The download stopped in the middle | network problem | start it again. Finished files are kept, half files are not |
| Old numbers after a rebuild | the page keeps the summary in memory | restart Streamlit |
| The test for the README fails | a rule changed, but the README did not | `python -m experiments.results` |
