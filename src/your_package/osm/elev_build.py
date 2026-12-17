from math import floor, isnan, nan

from your_package.osm.areas import Area
from your_package.osm.elev_tiles import TILE_PX, ZOOM, TileKey, global_px
from your_package.osm.project import Projector

GRID_STEP_M = 5.0
Raw = list[float]


class Mosaic:
    def __init__(self, tiles: dict[TileKey, tuple[float, ...]]) -> None:
        self._tiles = tiles

    def px(self, gx: int, gy: int) -> float:
        key = TileKey(gx // TILE_PX, gy // TILE_PX, ZOOM)
        tile = self._tiles.get(key)
        if tile is None:
            return nan
        return tile[(gy % TILE_PX) * TILE_PX + gx % TILE_PX]

    def at_geo(self, lat: float, lon: float) -> float:
        """Bilinear value treating each pixel value as sitting at its pixel centre."""
        gx, gy = global_px(lat, lon)
        gx -= 0.5
        gy -= 0.5
        i, j = floor(gx), floor(gy)
        tx, ty = gx - i, gy - j
        v00, v10 = self.px(i, j), self.px(i + 1, j)
        v01, v11 = self.px(i, j + 1), self.px(i + 1, j + 1)
        a = v00 * (1 - tx) + v10 * tx
        b = v01 * (1 - tx) + v11 * tx
        return a * (1 - ty) + b * ty


def grid_shape(area: Area, margin_m: float) -> tuple[float, int]:
    half = area.half_m + margin_m
    n = round(2 * half / GRID_STEP_M) + 1
    return -half, n


def sample_raw(
    area: Area, tiles: dict[TileKey, tuple[float, ...]], margin_m: float
) -> tuple[float, int, Raw]:
    """Sample the tile mosaic on the metre grid; NaN where a corner pixel has no data."""
    lo, n = grid_shape(area, margin_m)
    proj = Projector(area)
    mos = Mosaic(tiles)
    out: Raw = []
    for j in range(n):
        for i in range(n):
            lat, lon = proj.to_geo(lo + i * GRID_STEP_M, lo + j * GRID_STEP_M)
            v = mos.at_geo(lat, lon)
            out.append(v)
    return lo, n, out


def count_missing(values: Raw) -> int:
    return sum(isnan(v) for v in values)
