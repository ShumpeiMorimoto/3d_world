import numpy as np

from your_package.bl.fields import Field2D, make_field
from your_package.bl.snowv_terrain import ICE_END, ICE_HALF, RIVER_TERMS, SIZE

TEX = 2048
PX = SIZE / TEX
SNOW_A = np.array([0.44, 0.52, 0.66])
SNOW_B = np.array([0.52, 0.60, 0.74])
SNOW_MID = np.array([0.34, 0.42, 0.58])
SNOW_SH = np.array([0.22, 0.30, 0.48])
ICE_A = np.array([0.34, 0.52, 0.70])
ICE_B = np.array([0.24, 0.40, 0.60])
ICE_CRACK = np.array([0.72, 0.84, 0.94])
BANK = np.array([0.26, 0.28, 0.34])
TRAIL = np.array([0.38, 0.34, 0.33])
RUT = np.array([0.26, 0.24, 0.25])
WORN = np.array([0.42, 0.39, 0.39])
ROCK = np.array([0.46, 0.46, 0.51])
ROCK_MID = np.array([0.37, 0.38, 0.44])
ROCK_DK = np.array([0.28, 0.29, 0.34])
STONE = np.array([0.56, 0.54, 0.54])
FOREST_FLOOR = np.array([0.22, 0.27, 0.35])
SLOPE_STEP = 6.0
LIT_EDGE = 0.9
SHADE_EDGE = 0.7
ROCK_SLOPE = 1.0
ROCK_STEEP = 1.5
Rect = tuple[float, float, float, float, float]
Trail = tuple[float, float, float, float, float]


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _idx(v: float) -> int:
    return int(np.clip(round((v + SIZE / 2) / PX), 0, TEX))


def _window(x0: float, x1: float, y0: float, y1: float) -> tuple[slice, slice]:
    return slice(_idx(y0), _idx(y1) + 1), slice(_idx(x0), _idx(x1) + 1)


def _river(y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rx = sum(a * np.sin(y / p + ph) for a, p, ph in RIVER_TERMS)
    dx = sum(a / p * np.cos(y / p + ph) for a, p, ph in RIVER_TERMS)
    return rx, dx


def _rect_sd(x: np.ndarray, y: np.ndarray, r: Rect) -> np.ndarray:
    cx, cy, rot, w, d = r
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    lx, ly = c * (x - cx) + s * (y - cy), -s * (x - cx) + c * (y - cy)
    qx, qy = np.abs(lx) - w / 2, np.abs(ly) - d / 2
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def _mix(base: np.ndarray, colour: np.ndarray, m: np.ndarray) -> np.ndarray:
    return base * (1 - m[..., None]) + colour * m[..., None]


def paint(
    heights: Field2D,
    worn: list[Rect],
    trails: list[Trail],
    yards: list[Rect],
    spots: list[tuple[float, float, float]],
    sun: tuple[float, float, float],
    seed: int,
) -> np.ndarray:
    ax = (np.arange(TEX) + 0.5) * PX - SIZE / 2
    x, y = np.meshgrid(ax, ax)
    gx = (heights.sample(x + SLOPE_STEP, y) - heights.sample(x - SLOPE_STEP, y)) / (2 * SLOPE_STEP)
    gy = (heights.sample(x, y + SLOPE_STEP) - heights.sample(x, y - SLOPE_STEP)) / (2 * SLOPE_STEP)
    slope = np.hypot(gx, gy)
    wob = make_field(SIZE, 257, seed + 3, base_cells=40, octaves=2, lo=-0.5, hi=0.5).sample(x, y)
    blotch = make_field(SIZE, 513, seed + 9, base_cells=90, octaves=3).sample(x, y)
    macro = make_field(SIZE, 129, seed + 5, base_cells=9, octaves=3).sample(x, y)
    crack = make_field(SIZE, 513, seed + 11, base_cells=60, octaves=3).sample(x, y)
    sx, sy, sz = sun
    n = np.sqrt(gx * gx + gy * gy + 1.0)
    lam = (-gx * sx - gy * sy + sz) / n / sz
    base = np.where((macro > 0.5)[..., None], SNOW_B, SNOW_A)
    base = np.where((lam < LIT_EDGE)[..., None], SNOW_MID, base)
    base = np.where((lam < SHADE_EDGE)[..., None], SNOW_SH, base)
    floor = np.zeros((TEX, TEX))
    for cx, cy, r in spots:
        wy, wx = _window(cx - r - 2, cx + r + 2, cy - r - 2, cy + r + 2)
        d = np.hypot(x[wy, wx] - cx, y[wy, wx] - cy)
        floor[wy, wx] = np.maximum(floor[wy, wx], 1 - _smooth(r * 1.0, r * 1.1, d))
    base = _mix(base, FOREST_FLOOR, 0.75 * floor)
    steep = slope > ROCK_STEEP
    rock = np.where(steep[..., None], ROCK_MID, ROCK)
    rock = np.where((lam < SHADE_EDGE)[..., None], ROCK_DK, rock)
    rock_m = (slope + (blotch - 0.5) * 0.6 > ROCK_SLOPE).astype(float)
    base = _mix(base, rock, rock_m)
    for r in worn:
        cx, cy, _, w, d = r
        h = max(w, d) / 2 + 4.0
        wy, wx = _window(cx - h, cx + h, cy - h, cy + h)
        m = (1 - _smooth(0.0, 2.2, _rect_sd(x[wy, wx], y[wy, wx], r) + wob[wy, wx] * 2.0)) * 0.7
        base[wy, wx] = _mix(base[wy, wx], WORN, m)
    for r in yards:
        cx, cy, rot, w, d = r
        h = max(w, d) / 2 + 3.0
        wy, wx = _window(cx - h, cx + h, cy - h, cy + h)
        lx, ly = x[wy, wx] - cx, y[wy, wx] - cy
        cu, cv = np.floor(lx / 1.0), np.floor(ly / 1.0)
        pk = np.abs(np.sin(cu * 12.9898 + cv * 78.233) * 43758.5453) % 1.0
        fu, fv = lx - cu, ly - cv
        grout = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) < 0.07
        stone = STONE * (0.8 + 0.3 * pk[..., None])
        stone = np.where(grout[..., None], ROCK_DK, stone)
        m = (1 - _smooth(0.0, 1.5, _rect_sd(x[wy, wx], y[wy, wx], r) + wob[wy, wx])) * 0.9
        base[wy, wx] = _mix(base[wy, wx], stone, m)
    for x0, y0, x1, y1, hw in trails:
        pad = hw + 3.0
        wy, wx = _window(min(x0, x1) - pad, max(x0, x1) + pad, min(y0, y1) - pad, max(y0, y1) + pad)
        px, py = x[wy, wx], y[wy, wx]
        dx, dy = x1 - x0, y1 - y0
        ln = max(dx * dx + dy * dy, 1e-6)
        u = np.clip(((px - x0) * dx + (py - y0) * dy) / ln, 0, 1)
        dist = np.hypot(px - (x0 + u * dx), py - (y0 + u * dy))
        m = 1 - _smooth(hw - 0.5, hw + 0.7, dist + wob[wy, wx] * 0.7)
        blk = _mix(base[wy, wx], TRAIL, m * 0.92)
        if hw > 1.5:
            perp = ((px - x0) * dy - (py - y0) * dx) / np.sqrt(ln)
            rut = (1 - _smooth(0.1, 0.34, np.abs(np.abs(perp) - 0.8))) * m
            blk = _mix(blk, RUT, rut * 0.55)
        base[wy, wx] = blk
    rx, rdx = _river(y)
    d = np.abs(x - rx) / np.sqrt(1 + rdx**2)
    end = 1 - _smooth(ICE_END - 18.0, ICE_END - 2.0, np.abs(y))
    bank = (1 - _smooth(ICE_HALF + 0.6, ICE_HALF + 2.4, d + wob)) * end
    ice = (1 - _smooth(ICE_HALF - 0.5, ICE_HALF + 0.5, d + wob * 0.5)) * end
    base = _mix(base, BANK, bank * 0.8)
    icol = np.where((blotch > 0.5)[..., None], ICE_B, ICE_A)
    ridge = 1 - _smooth(0.0, 0.025, np.abs(crack - 0.5))
    icol = icol * (1 - ridge[..., None] * 0.6) + ICE_CRACK * ridge[..., None] * 0.6
    base = _mix(base, icol, ice)
    img = np.clip(base, 0.0, 1.0)
    return np.roll(img, -TEX // 2, axis=(0, 1)).reshape(-1, 3)
