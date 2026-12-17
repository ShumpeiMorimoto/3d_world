import numpy as np

from your_package.bl.fields import Field2D, make_field
from your_package.bl.jungr_terrain import SIZE, WHALF

TEX = 2048
PX = SIZE / TEX
LITTER = (np.array([0.38, 0.27, 0.14]), np.array([0.45, 0.33, 0.16]), np.array([0.34, 0.33, 0.15]))
SHADE = np.array([0.33, 0.24, 0.14])
LEAF = np.array([0.60, 0.41, 0.15])
CAMP_IN = np.array([0.52, 0.42, 0.27])
DAPPLE = np.array([0.52, 0.43, 0.21])
FERN = np.array([0.28, 0.35, 0.14])
MOLD = np.array([0.25, 0.17, 0.10])
MOSS = np.array([0.27, 0.37, 0.14])
ROCK = np.array([0.43, 0.41, 0.36])
ROCK_DK = np.array([0.31, 0.30, 0.28])
MUD = np.array([0.38, 0.28, 0.16])
BED = np.array([0.30, 0.24, 0.14])
PAVE = (np.array([0.56, 0.54, 0.47]), np.array([0.45, 0.45, 0.40]), np.array([0.50, 0.55, 0.40]))
GROUT = np.array([0.34, 0.32, 0.27])
PAVE_MOSS = np.array([0.30, 0.42, 0.16])
DIRT = np.array([0.50, 0.39, 0.23])
CAMP_GND = np.array([0.44, 0.35, 0.22])
FOOT = np.array([0.46, 0.45, 0.41])
Rect = tuple[float, float, float, float, float]
Trail = tuple[float, float, float, float, float]
Spot = tuple[float, float, float]


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _mix(base: np.ndarray, colour: np.ndarray, m: np.ndarray) -> np.ndarray:
    return base * (1 - m[..., None]) + colour * m[..., None]


def _idx(v: float) -> int:
    return int(np.clip(round((v + SIZE / 2) / PX), 0, TEX))


def _window(x0: float, x1: float, y0: float, y1: float) -> tuple[slice, slice]:
    return slice(_idx(y0), _idx(y1) + 1), slice(_idx(x0), _idx(x1) + 1)


def _rect_sd(x: np.ndarray, y: np.ndarray, r: Rect) -> np.ndarray:
    cx, cy, rot, w, d = r
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    lx, ly = c * (x - cx) + s * (y - cy), -s * (x - cx) + c * (y - cy)
    qx, qy = np.abs(lx) - w / 2, np.abs(ly) - d / 2
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def _pave(x: np.ndarray, y: np.ndarray, moss: np.ndarray, tile: float) -> np.ndarray:
    cu, cv = np.floor(x / tile), np.floor(y / tile)
    pk = np.abs(np.sin(cu * 12.9898 + cv * 78.233) * 43758.5453) % 1.0
    pk2 = np.abs(np.sin(cu * 39.346 + cv * 11.135) * 24634.6345) % 1.0
    idx = np.minimum((pk * 3).astype(int), 2)
    col = np.stack([np.choose(idx, [p[k] for p in PAVE]) for k in range(3)], axis=-1)
    col = _mix(col, PAVE_MOSS, moss * (pk2 > 0.5) * 0.8)
    fu, fv = x / tile - cu, y / tile - cv
    edge = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) * tile
    return np.where((edge < 0.1)[..., None], GROUT, col)


def paint(
    heights: Field2D,
    plaza: Rect,
    avenue: Rect,
    camp: tuple[float, float],
    trails: list[Trail],
    spots: list[Spot],
    foot: Rect,
    seed: int,
) -> np.ndarray:
    ax = (np.arange(TEX) + 0.5) * PX - SIZE / 2
    x, y = np.meshgrid(ax, ax)
    step = 4.0
    gx = (heights.sample(x + step, y) - heights.sample(x - step, y)) / (2 * step)
    gy = (heights.sample(x, y + step) - heights.sample(x, y - step)) / (2 * step)
    slope = np.hypot(gx, gy)
    wob = make_field(SIZE, 257, seed + 3, base_cells=40, octaves=2, lo=-0.5, hi=0.5).sample(x, y)
    macro = make_field(SIZE, 129, seed + 5, base_cells=8, octaves=2).sample(x, y)
    moss_f = make_field(SIZE, 257, seed + 7, base_cells=16, octaves=2).sample(x, y)
    dap = make_field(SIZE, 257, seed + 9, base_cells=36, octaves=2).sample(x, y)
    leaf = make_field(SIZE, 257, seed + 13, base_cells=24, octaves=2).sample(x, y)
    base = np.where((macro < 0.4)[..., None], LITTER[0], LITTER[1])
    base = np.where((macro > 0.62)[..., None], LITTER[2], base)
    base = _mix(base, MOSS, (moss_f > 0.6).astype(float) * 0.85)
    shade = np.zeros((TEX, TEX))
    for cx, cy, r in spots:
        wy, wx = _window(cx - r - 2, cx + r + 2, cy - r - 2, cy + r + 2)
        d = np.hypot(x[wy, wx] - cx, y[wy, wx] - cy)
        shade[wy, wx] = np.maximum(shade[wy, wx], 1 - _smooth(r * 0.92, r * 1.0, d))
    base = _mix(base, SHADE, 0.72 * shade)
    lit = ((dap > 0.64) & (shade > 0.5)).astype(float)
    base = _mix(base, DAPPLE, lit * 0.9)
    base = _mix(base, FERN, (dap < 0.32).astype(float) * 0.65)
    base = _mix(base, MOLD, (wob > 0.22).astype(float) * 0.6)
    base = _mix(base, LEAF, (leaf > 0.64).astype(float) * 0.9)
    base = _mix(base, ROCK, (slope + wob * 0.3 > 0.85).astype(float))
    base = _mix(base, ROCK_DK, (slope + wob * 0.3 > 1.3).astype(float))
    base = _mix(base, MOSS, ((slope > 0.85) & (moss_f > 0.5)).astype(float) * 0.8)
    rx = 48.0 + 9.0 * np.sin(y / 42.0 + 0.8) + 3.5 * np.sin(y / 16.0 + 2.0)
    rdx = 9.0 / 42.0 * np.cos(y / 42.0 + 0.8) + 3.5 / 16.0 * np.cos(y / 16.0 + 2.0)
    d = np.abs(x - rx) / np.sqrt(1 + rdx**2)
    base = _mix(base, MUD, 1 - _smooth(WHALF + 1.4, WHALF + 3.4, d + wob * 0.8))
    base = _mix(base, BED, 1 - _smooth(WHALF - 0.5, WHALF + 0.5, d))
    for rect, tile in ((plaza, 2.0), (avenue, 2.0), (foot, 3.0)):
        cx, cy, _, w, dd = rect
        h = max(w, dd) / 2 + 4.0
        wy, wx = _window(cx - h, cx + h, cy - h, cy + h)
        xs, ys = x[wy, wx], y[wy, wx]
        mo = (moss_f[wy, wx] > 0.4).astype(float)
        sd = _rect_sd(xs, ys, rect) + wob[wy, wx] * 1.6
        m = (1 - _smooth(-0.2, 0.5, sd)) * (1 - (dap[wy, wx] > 0.62).astype(float) * 0.9)
        base[wy, wx] = _mix(base[wy, wx], _pave(xs, ys, mo, tile), m)
    for x0, y0, x1, y1, hw in trails:
        pad = hw + 3.0
        wy, wx = _window(min(x0, x1) - pad, max(x0, x1) + pad, min(y0, y1) - pad, max(y0, y1) + pad)
        px, py = x[wy, wx], y[wy, wx]
        dx, dy = x1 - x0, y1 - y0
        ln = max(dx * dx + dy * dy, 1e-6)
        u = np.clip(((px - x0) * dx + (py - y0) * dy) / ln, 0, 1)
        dist = np.hypot(px - (x0 + u * dx), py - (y0 + u * dy))
        m = 1 - _smooth(hw - 0.4, hw + 0.5, dist + wob[wy, wx] * 0.7)
        base[wy, wx] = _mix(base[wy, wx], DIRT, m * 0.95)
    cx, cy = camp
    wy, wx = _window(cx - 14, cx + 14, cy - 14, cy + 14)
    dd = np.hypot(x[wy, wx] - cx, y[wy, wx] - cy) + wob[wy, wx] * 1.5
    base[wy, wx] = _mix(base[wy, wx], CAMP_GND, 1 - _smooth(9.0, 9.8, dd))
    base[wy, wx] = _mix(base[wy, wx], CAMP_IN, 1 - _smooth(4.6, 5.2, dd))
    img = np.clip(base, 0.0, 1.0) ** 1.6
    return np.roll(img, -TEX // 2, axis=(0, 1)).reshape(-1, 3)
