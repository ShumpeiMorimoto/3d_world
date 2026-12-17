import re
from dataclasses import dataclass
from math import atan, cos, floor, log, nan, pi, radians, sinh, tan

from your_package.osm.areas import Area

ZOOM = 15
TILE_PX = 256
LAYER = "dem5a"
MIN_PLAUSIBLE_M = -200.0
MAX_PLAUSIBLE_M = 4000.0
_VALUE = re.compile(r"-?\d{1,4}(\.\d{1,3})?")


@dataclass(frozen=True, slots=True)
class TileKey:
    x: int
    y: int
    z: int = ZOOM


def global_px(lat: float, lon: float, z: int = ZOOM) -> tuple[float, float]:
    """Web-mercator pixel coordinates (edge-based) at zoom z."""
    n = 2**z * TILE_PX
    gx = (lon + 180.0) / 360.0 * n
    lr = radians(lat)
    gy = (1.0 - log(tan(lr) + 1.0 / cos(lr)) / pi) / 2.0 * n
    return gx, gy


def geo_of_px(gx: float, gy: float, z: int = ZOOM) -> tuple[float, float]:
    n = 2**z * TILE_PX
    lon = gx / n * 360.0 - 180.0
    lat = atan(sinh(pi * (1.0 - 2.0 * gy / n))) * 180.0 / pi
    return lat, lon


def tiles_covering(area: Area, margin_m: float, z: int = ZOOM) -> list[TileKey]:
    s, w, n, e = Area(area.name, area.lat, area.lon, area.half_m + margin_m).bbox()
    x0, y1 = global_px(s, w, z)
    x1, y0 = global_px(n, e, z)
    return [
        TileKey(tx, ty, z)
        for ty in range(floor(y0 / TILE_PX), floor(y1 / TILE_PX) + 1)
        for tx in range(floor(x0 / TILE_PX), floor(x1 / TILE_PX) + 1)
    ]


def tile_url(key: TileKey) -> str:
    return f"https://cyberjapandata.gsi.go.jp/xyz/{LAYER}/{key.z}/{key.x}/{key.y}.txt"


def parse_tile_text(text: str) -> tuple[float, ...]:
    """256x256 values row-major (row 0 = north); NaN for the 'e' no-data mark."""
    lines = text.strip("\r\n").split("\n")
    if len(lines) != TILE_PX:
        raise ValueError(f"tile has {len(lines)} rows, expected {TILE_PX}")
    out: list[float] = []
    for i, line in enumerate(lines):
        cells = line.strip().split(",")
        if len(cells) != TILE_PX:
            raise ValueError(f"row {i} has {len(cells)} values, expected {TILE_PX}")
        for cell in cells:
            if cell == "e":
                out.append(nan)
            elif _VALUE.fullmatch(cell):
                v = float(cell)
                if not MIN_PLAUSIBLE_M <= v <= MAX_PLAUSIBLE_M:
                    raise ValueError(f"implausible elevation {cell!r} in row {i}")
                out.append(v)
            else:
                raise ValueError(f"unexpected token {cell!r} in row {i}")
    return tuple(out)
