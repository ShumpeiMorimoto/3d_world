import json
import urllib.parse
import urllib.request
from pathlib import Path

from your_package.osm.areas import Area

ENDPOINTS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
USER_AGENT = "lowpoly-world-builder/0.1"
TIMEOUT_S = 180


def build_query(area: Area) -> str:
    s, w, n, e = area.bbox()
    box = f"({s:.6f},{w:.6f},{n:.6f},{e:.6f})"
    parts = [
        f'way["building"]{box};',
        f'relation["building"]{box};',
        f'way["building:part"]{box};',
        f'way["highway"]{box};',
        f'way["railway"]{box};',
        f'node["highway"="crossing"]{box};',
        f'node["highway"="traffic_signals"]{box};',
        f'way["footway"="crossing"]{box};',
        f'node["railway"="subway_entrance"]{box};',
        f'node["natural"="tree"]{box};',
        f'node["highway"="street_lamp"]{box};',
        f'node["amenity"="police"]{box};',
        f'node["amenity"="vending_machine"]{box};',
        f'node["amenity"="bench"]{box};',
        f'node["tourism"="artwork"]{box};',
        f'node["barrier"="bollard"]{box};',
    ]
    return "[out:json][timeout:120];\n(\n" + "\n".join(parts) + "\n);\nout body geom;"


def post_query(query: str) -> bytes:
    body = urllib.parse.urlencode({"data": query}).encode()
    last: Exception | None = None
    for url in ENDPOINTS:
        req = urllib.request.Request(url, data=body, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
                data = resp.read()
            json.loads(data)
            return data
        except (OSError, ValueError) as exc:
            last = exc
    raise RuntimeError(f"all Overpass endpoints failed: {last}")


def cache_path(repo: Path, area: Area) -> Path:
    return repo / ".cache" / "osm" / f"{area.name}.json"


def fetch_area(repo: Path, area: Area, force: bool) -> Path:
    path = cache_path(repo, area)
    if path.exists() and not force:
        return path
    data = post_query(build_query(area))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path
