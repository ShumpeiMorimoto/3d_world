import json
from pathlib import Path

from your_package.osm.areas import get_area
from your_package.osm.parse import parse_osm
from your_package.osm.types import OsmData

REPO = Path(__file__).resolve().parents[3]


def load_osm(area_name: str, repo: Path = REPO) -> OsmData:
    area = get_area(area_name)
    path = repo / ".cache" / "osm" / f"{area_name}.json"
    with path.open(encoding="utf-8") as f:
        return parse_osm(json.load(f), area)
