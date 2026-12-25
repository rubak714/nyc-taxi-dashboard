"""Download TLC Yellow Taxi files and the zone lookup into data/raw."""

import argparse
import shutil
import urllib.request
from pathlib import Path

BASE = "https://d37ci6vzurychx.cloudfront.net"
RAW = Path("data/raw")


def fetch(url: str, target: Path) -> None:
    if target.exists():
        print(f"have  {target.name}")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(url, timeout=60) as response, part.open("wb") as out:
        shutil.copyfileobj(response, out)
    # Rename last, so an interrupted download is never mistaken for a finished one.
    part.rename(target)
    print(f"saved {target.name} ({target.stat().st_size / 1e6:.0f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2025)
    parser.add_argument("--months", type=int, nargs="+", default=list(range(1, 13)))
    args = parser.parse_args()

    fetch(f"{BASE}/misc/taxi_zone_lookup.csv", RAW / "taxi_zone_lookup.csv")
    for month in args.months:
        name = f"yellow_tripdata_{args.year}-{month:02d}.parquet"
        fetch(f"{BASE}/trip-data/{name}", RAW / name)


if __name__ == "__main__":
    main()
