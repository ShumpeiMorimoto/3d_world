import time
import urllib.request
from pathlib import Path

from your_package.osm.areas import Area
from your_package.osm.elev_tiles import TileKey, parse_tile_text, tile_url, tiles_covering
from your_package.osm.fetch import TIMEOUT_S, USER_AGENT

MARGIN_M = 50.0
INTERVAL_S = 1.0
MAX_BYTES = 2_000_000


def cache_dir(repo: Path, area: Area) -> Path:
    return repo / ".cache" / "gsi" / area.name


def tile_path(repo: Path, area: Area, key: TileKey) -> Path:
    return cache_dir(repo, area) / f"dem5a_{key.z}_{key.x}_{key.y}.txt"


def _download(key: TileKey) -> str:
    req = urllib.request.Request(tile_url(key), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
        data = resp.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"tile {key} larger than {MAX_BYTES} bytes")
    return data.decode("ascii")


def fetch_tiles(repo: Path, area: Area, force: bool) -> dict[TileKey, tuple[float, ...]]:
    out: dict[TileKey, tuple[float, ...]] = {}
    fetched = False
    for key in tiles_covering(area, MARGIN_M):
        path = tile_path(repo, area, key)
        if force or not path.exists():
            if fetched:
                time.sleep(INTERVAL_S)
            text = _download(key)
            fetched = True
            parse_tile_text(text)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="ascii", newline="\n")
        out[key] = parse_tile_text(path.read_text(encoding="ascii"))
    return out
