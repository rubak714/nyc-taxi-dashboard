"""Turn the TLC zone shapefile into the small map file the dashboard draws.

Needed once, not in every rebuild: pip install -r requirements-dev.txt
"""

import json
import zipfile

import shapefile
from shapely.geometry import mapping, shape
from shapely.ops import unary_union

from taxi.build import RAW, SUMMARY
from taxi.download import BASE, fetch


def main() -> None:
    archive = RAW / "taxi_zones.zip"
    fetch(f"{BASE}/misc/taxi_zones.zip", archive)
    with zipfile.ZipFile(archive) as files:
        files.extractall(RAW)

    # The shapefile lists a few zones in several parts, so parts are joined by ID.
    parts: dict[int, list] = {}
    with shapefile.Reader(str(RAW / "taxi_zones" / "taxi_zones.shp")) as reader:
        for item in reader.iterShapeRecords():
            parts.setdefault(item.record["LocationID"], []).append(shape(item.shape))

    features = []
    for zone_id, shapes in sorted(parts.items()):
        # Coordinates are feet on a flat New York grid. 150 feet is invisible at this size.
        outline = unary_union(shapes).simplify(150)
        geometry = json.loads(json.dumps(mapping(outline)), parse_float=lambda x: round(float(x)))
        features.append({"type": "Feature", "id": zone_id, "geometry": geometry})
    target = SUMMARY / "zones.geojson"
    target.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":"))
    )
    print(f"{len(features)} zones, {target.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
