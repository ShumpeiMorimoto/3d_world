import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Plot:
    x: float
    y: float
    rot: float
    w: float
    d: float


def _corners(p: Plot, margin: float) -> np.ndarray:
    hw, hd = p.w / 2 + margin, p.d / 2 + margin
    local = np.array([[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]])
    c, s = math.cos(p.rot), math.sin(p.rot)
    rot = np.array([[c, -s], [s, c]])
    return local @ rot.T + np.array([p.x, p.y])


def _axes(p: Plot) -> list[np.ndarray]:
    c, s = math.cos(p.rot), math.sin(p.rot)
    return [np.array([c, s]), np.array([-s, c])]


def overlaps(a: Plot, b: Plot, margin: float) -> bool:
    ca, cb = _corners(a, margin), _corners(b, 0.0)
    for axis in _axes(a) + _axes(b):
        pa, pb = ca @ axis, cb @ axis
        if pa.max() < pb.min() or pb.max() < pa.min():
            return False
    return True


def make_plots(
    rng: np.random.Generator,
    count: int,
    plaza_radius: float,
    outer_radius: float,
    street_half_width: float = 3.2,
    gap: float = 3.0,
) -> list[Plot]:
    plots: list[Plot] = []
    for _ in range(4000):
        if len(plots) >= count:
            break
        w, d = rng.uniform(5.2, 9.4), rng.uniform(5.0, 8.2)
        r = plaza_radius + 3.0 + rng.gamma(2.2, 6.0)
        if r > outer_radius:
            continue
        ang = rng.uniform(0, 2 * math.pi)
        x, y = r * math.cos(ang), r * math.sin(ang)
        rot = math.atan2(-y, -x) - math.pi / 2 + math.radians(rng.uniform(-14, 14))
        cand = Plot(x, y, rot, w, d)
        corners = _corners(cand, 0.0)
        if np.hypot(corners[:, 0], corners[:, 1]).min() < plaza_radius + 1.0:
            continue
        if (np.abs(corners[:, 1]) < street_half_width).any() and abs(x) > plaza_radius - 2:
            continue
        if any(overlaps(cand, o, gap) or overlaps(o, cand, gap) for o in plots):
            continue
        plots.append(cand)
    return plots


def distance_to_plots(x: np.ndarray, y: np.ndarray, plots: list[Plot]) -> np.ndarray:
    best = np.full_like(x, 1e9, dtype=float)
    for p in plots:
        c, s = math.cos(p.rot), math.sin(p.rot)
        dx, dy = x - p.x, y - p.y
        lx, ly = c * dx + s * dy, -s * dx + c * dy
        qx, qy = np.abs(lx) - p.w / 2, np.abs(ly) - p.d / 2
        outside = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
        inside = np.minimum(np.maximum(qx, qy), 0)
        best = np.minimum(best, outside + inside)
    return best
