import json
import sys
from pathlib import Path

from your_package.osm.areas import get_area
from your_package.osm.elev_cli import run_elev
from your_package.osm.fetch import fetch_area
from your_package.osm.map_png import write_map
from your_package.osm.parse import parse_osm
from your_package.osm.summary import summarize


def run_osm(repo: Path, area_name: str, force: bool, elev: bool = False) -> int:
    try:
        area = get_area(area_name)
    except KeyError as exc:
        print(exc.args[0], file=sys.stderr)
        return 2
    path = fetch_area(repo, area, force)
    if elev:
        return run_elev(repo, area, force)
    with path.open(encoding="utf-8") as f:
        raw = json.load(f)
    data = parse_osm(raw, area)
    print(summarize(data))
    out = repo / ".scratch" / "osm" / area.name
    write_map(data, out)
    print(f"map: {out / 'map.png'}\nlegend: {out / 'legend.txt'}")
    return 0
