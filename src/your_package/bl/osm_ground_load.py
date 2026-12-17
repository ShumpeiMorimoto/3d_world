from pathlib import Path

from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_ground_shape import shaped_ground
from your_package.bl.osm_load import REPO
from your_package.osm.elev_field import HeightField
from your_package.osm.types import OsmData


def _rail_lines(data: OsmData) -> list[tuple[tuple[float, float], ...]]:
    return [
        r.points
        for r in data.rails
        if not r.tunnel and r.railway not in ("platform", "subway_entrance") and len(r.points) >= 2
    ]


def load_ground(area_name: str, data: OsmData, repo: Path = REPO) -> Ground:
    path = repo / ".cache" / "gsi" / area_name / "height.json"
    if not path.exists():
        print(f"[osm] no height data at {path}: flat ground")
        return FLAT
    field, _ = HeightField.load(path)
    return shaped_ground(field, _rail_lines(data))
