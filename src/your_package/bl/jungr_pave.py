import numpy as np

CELL = 1.15
MARGIN = 1.2
PPM = 32
SLAB = (
    np.array([0.60, 0.55, 0.45]),
    np.array([0.50, 0.47, 0.38]),
    np.array([0.55, 0.55, 0.42]),
    np.array([0.66, 0.60, 0.47]),
)
JOINT = np.array([0.20, 0.17, 0.12])
MOSS = np.array([0.30, 0.44, 0.15])
SOIL = np.array([0.36, 0.26, 0.14])
GRASS = np.array([0.34, 0.50, 0.17])


def _hash(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    return np.abs(np.sin(a * 12.9898 + b * 78.233 + k) * 43758.5453) % 1.0


def _noise(x: np.ndarray, y: np.ndarray, seed: int, scale: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = np.zeros_like(x)
    for _ in range(4):
        a, b, p = rng.uniform(0.6, 1.6) / scale, rng.uniform(-1.6, 1.6) / scale, rng.uniform(0, 6.3)
        out += np.sin(a * x + b * y + p) * np.sin(b * x - a * y + 2 * p)
    return out / 4.0 * 0.5 + 0.5


def _cells(x: np.ndarray, y: np.ndarray, seed: int) -> tuple[np.ndarray, ...]:
    ix, iy = np.floor(x / CELL), np.floor(y / CELL)
    best = np.full(x.shape, 1e9)
    second = np.full(x.shape, 1e9)
    bx = np.zeros_like(x)
    by = np.zeros_like(x)
    sx = np.zeros_like(x)
    sy = np.zeros_like(x)
    k = float(seed)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy
            px = (cx + 0.5 + (_hash(cx, cy, k) - 0.5) * 0.76) * CELL
            py = (cy + 0.5 + (_hash(cx, cy, k + 3.1) - 0.5) * 0.76) * CELL
            dist = (x - px) ** 2 + (y - py) ** 2 - _hash(cx, cy, k + 7.7) * 0.55 * CELL**2
            win = dist < best
            sec = ~win & (dist < second)
            second = np.where(win, best, np.where(sec, dist, second))
            sx, sy = (
                np.where(win, bx, np.where(sec, px, sx)),
                np.where(win, by, np.where(sec, py, sy)),
            )
            best = np.where(win, dist, best)
            bx, by = np.where(win, px, bx), np.where(win, py, by)
    gap = np.hypot(bx - sx, by - sy) + 1e-6
    return bx, by, (second - best) / (2 * gap)


def pave_image(w: float, d: float, seed: int) -> np.ndarray:
    tw, th = round((w + 2 * MARGIN) * PPM), round((d + 2 * MARGIN) * PPM)
    x = (np.arange(tw) + 0.5) / PPM - MARGIN
    y = (np.arange(th) + 0.5) / PPM - MARGIN
    xx, yy = np.meshgrid(x, y)
    px, py, bd = _cells(xx, yy, seed)
    h1, h2, h3 = (_hash(px, py, k) for k in (1.3, 5.9, 9.4))
    col = np.stack(
        [np.choose(np.minimum((h1 * 4).astype(int), 3), [s[k] for s in SLAB]) for k in range(3)], -1
    )
    col = (
        col
        * (0.9 + 0.2 * h2[..., None])
        * (1 + 0.06 * np.clip((xx - px) * 0.8 + (yy - py) * 0.4, -1, 1))[..., None]
    )
    n1, n2 = _noise(xx, yy, seed + 1, 3.5), _noise(xx, yy, seed + 2, 0.7)
    moss = np.clip((0.12 - bd) / 0.12, 0, 1) * (n2 > 0.42) + (n1 > 0.7) * 0.5 * (h3 > 0.5)
    col = (
        col * (1 - 0.8 * np.clip(moss, 0, 1)[..., None])
        + MOSS * 0.8 * np.clip(moss, 0, 1)[..., None]
    )
    ang = h3 * 6.283
    along = (xx - px) * np.cos(ang) + (yy - py) * np.sin(ang)
    across = -(xx - px) * np.sin(ang) + (yy - py) * np.cos(ang)
    crack = (
        (h2 > 0.82) & (np.abs(across + 0.1 * np.sin(along * 7)) < 0.022) & (np.abs(along) < 0.55)
    )
    col = np.where(crack[..., None], JOINT, col)
    joint = 1 - np.clip((bd - 0.035) / 0.04, 0, 1)
    col = col * (1 - joint[..., None]) + JOINT * joint[..., None]
    edge_c = np.minimum(np.minimum(px, w - px), np.minimum(py, d - py))
    rag = MARGIN * 0.5 + 1.0 * _noise(px, py, seed + 3, 4.0)
    gone = (
        (h1 < 0.05)
        | (edge_c < rag - 0.6)
        | (np.minimum(np.minimum(xx, w - xx), np.minimum(yy, d - yy)) < 0.0)
    )
    tuft = _noise(xx, yy, seed + 4, 0.35) > 0.5
    soil = np.where(tuft[..., None], GRASS, SOIL)
    col = np.where(gone[..., None], soil, col)
    ring = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, d - yy))
    out = np.where((ring < 0.0)[..., None], SOIL, col)
    return np.clip(out, 0.0, 1.0) ** 1.6
