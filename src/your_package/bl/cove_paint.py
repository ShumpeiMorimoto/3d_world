import numpy as np

from your_package.bl.cove_terrain import BEACH_TOP, SIZE
from your_package.bl.fields import Field2D, make_field

TEX = 2048
SAND_DRY = np.array([0.82, 0.70, 0.48])
SAND_WET = np.array([0.56, 0.45, 0.30])
FOAM = np.array([0.92, 0.92, 0.86])
GRASS_A = np.array([0.27, 0.48, 0.17])
GRASS_B = np.array([0.50, 0.66, 0.25])
DIRT = np.array([0.60, 0.45, 0.29])
ROCK = np.array([0.60, 0.54, 0.48])
ROCK_DK = np.array([0.40, 0.36, 0.34])
STONE = np.array([0.62, 0.57, 0.50])
OCHRE = np.array([0.74, 0.60, 0.42])
Rect = tuple[float, float, float, float, float]
Trail = tuple[float, float, float, float, float]


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _rect_sd(x: np.ndarray, y: np.ndarray, r: Rect) -> np.ndarray:
    cx, cy, rot, w, d = r
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    lx, ly = c * (x - cx) + s * (y - cy), -s * (x - cx) + c * (y - cy)
    qx, qy = np.abs(lx) - w / 2, np.abs(ly) - d / 2
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def _seg_dist(x: np.ndarray, y: np.ndarray, t: Trail) -> np.ndarray:
    x0, y0, x1, y1, _ = t
    dx, dy = x1 - x0, y1 - y0
    u = np.clip(((x - x0) * dx + (y - y0) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
    return np.hypot(x - (x0 + u * dx), y - (y0 + u * dy))


def _cobble(
    base: np.ndarray, x: np.ndarray, y: np.ndarray, r: Rect, wob: np.ndarray, grain: np.ndarray
) -> np.ndarray:
    cx, cy, rot, _, _ = r
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    lx, ly = c * (x - cx) + s * (y - cy), -s * (x - cx) + c * (y - cy)
    cu, cv = np.floor(lx / 0.9 + 0.0), np.floor(ly / 0.9)
    pick = np.abs(np.sin(cu * 12.9898 + cv * 78.233) * 43758.5453) % 1.0
    fu, fv = lx / 0.9 - cu, ly / 0.9 - cv
    grout = (np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) < 0.07)[:, None]
    stone = STONE[None, :] * (0.82 + 0.3 * pick[:, None]) * (0.95 + 0.1 * (grain[:, None] - 0.5))
    stone = np.where(grout, ROCK_DK[None, :] * 0.9, stone)
    m = ((1 - _smooth(0.0, 1.5, _rect_sd(x, y, r) + wob * 1.5)) * 0.95)[:, None]
    return base * (1 - m) + stone * m


def paint(
    heights: Field2D, worn: list[Rect], trails: list[Trail], yards: list[Rect], seed: int
) -> np.ndarray:
    u = (np.arange(TEX) + 0.5) / TEX
    world = ((u + 0.5) % 1.0 - 0.5) * SIZE
    x, y = np.meshgrid(world, world)
    x, y = x.ravel(), y.ravel()
    z = heights.sample(x, y)
    slope = heights.slope(x, y)
    wob = make_field(SIZE, 257, seed + 3, base_cells=40, octaves=2, lo=-0.5, hi=0.5).sample(x, y)
    macro = _smooth(0.2, 0.8, make_field(SIZE, 129, seed + 5, base_cells=9, octaves=3).sample(x, y))
    blotch = make_field(SIZE, 513, seed + 9, base_cells=90, octaves=3).sample(x, y)
    grain = make_field(SIZE, TEX, seed + 6, base_cells=300, octaves=2).values.ravel()
    zz = z + wob * 0.5
    grass = GRASS_A[None, :] * (1 - macro[:, None]) + GRASS_B[None, :] * macro[:, None]
    ripple = 0.94 + 0.06 * np.sin((x * 0.7 + y * 0.35) + blotch * 7.0)
    dry = SAND_DRY[None, :] * (ripple * (0.96 + 0.08 * (grain - 0.5)))[:, None]
    wet = _smooth(0.0, 0.25, zz) * (1 - _smooth(0.5, 1.1, zz))
    wet_m = np.clip(1 - _smooth(0.0, 0.95, zz) + 0.0, 0, 1)[:, None]
    sand = dry * (1 - wet_m) + SAND_WET[None, :] * wet_m
    foam = (_smooth(-0.1, 0.02, zz) * (1 - _smooth(0.12, 0.3, zz)) * (0.55 + 0.45 * blotch))[
        :, None
    ]
    sand = sand * (1 - foam) + FOAM[None, :] * foam
    del wet
    to_grass = _smooth(BEACH_TOP - 0.1, BEACH_TOP + 0.9, zz + (blotch - 0.5) * 0.9)[:, None]
    base = sand * (1 - to_grass) + grass * to_grass
    worn_d = np.full(len(x), 1e9)
    for r in worn:
        worn_d = np.minimum(worn_d, _rect_sd(x, y, r))
    worn_m = ((1 - _smooth(0.0, 3.0, worn_d + wob * 2)) * 0.8)[:, None]
    base = base * (1 - worn_m) + DIRT[None, :] * (0.92 + 0.1 * (grain - 0.5))[:, None] * worn_m
    for r in yards:
        base = _cobble(base, x, y, r, wob, grain)
    for t in trails:
        m = (1 - _smooth(t[4] - 0.4, t[4] + 0.5, _seg_dist(x, y, t) + wob * 0.6))[:, None]
        base = base * (1 - m) + DIRT[None, :] * 1.06 * m
    layer = np.floor((z + wob * 0.35) / 0.9)
    pick = np.abs(np.sin(layer * 12.9898) * 43758.5453) % 1.0
    band = np.where(
        pick[:, None] < 0.4,
        OCHRE[None, :],
        np.where(pick[:, None] < 0.75, ROCK[None, :], ROCK_DK[None, :]),
    )
    seam = 1.0 - 0.18 * (
        1.0 - _smooth(0.0, 0.12, np.abs((z + wob * 0.35) / 0.9 - np.round((z + wob * 0.35) / 0.9)))
    )
    rock = band * seam[:, None] * (0.92 + 0.16 * (grain[:, None] - 0.5))
    rock_m = _smooth(0.42, 0.8, slope + (blotch - 0.5) * 0.25)[:, None]
    moss = (_smooth(0.55, 0.95, slope) * (1 - _smooth(8.0, 15.0, z)) * 0.0)[:, None]
    base = base * (1 - rock_m) + rock * rock_m
    base = base * (1 - moss)
    var = 0.93 + 0.14 * (blotch - 0.5)
    return np.clip(base * var[:, None], 0.0, 1.0)
