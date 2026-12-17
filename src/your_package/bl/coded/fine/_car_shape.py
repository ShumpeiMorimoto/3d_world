import math
from dataclasses import dataclass

Pt = tuple[float, float]


@dataclass(frozen=True)
class Shape:
    half_len: float
    hw: float
    wheel_ys: tuple[float, ...]
    wheel_r: float
    arch_r: float
    sill: float
    floor: float
    belt: float
    hood: tuple[Pt, ...]
    roof: tuple[Pt, ...]
    cabin_ys: tuple[float, ...]
    cabin_w: float
    front: tuple[float, float, float]
    rear: tuple[float, float, float]
    x_in: float
    tumble: tuple[float, float] = (0.12, 0.27)
    flare: float = 0.025
    y_min: float | None = None
    y_max: float | None = None
    ridge: float = 0.03
    roof_ys: tuple[float, ...] = ()
    door_ys: tuple[float, ...] = (-0.78, 0.14, 1.12)
    handle_ys: tuple[float, ...] = (-0.15, 0.82)
    fin_y: float | None = 0.68
    bumper_h: float = 0.26
    bumper_z: float | None = None
    glass_to: float | None = None
    mirror_reach: float = 0.22


def bz(s: Shape) -> float:
    return s.sill - 0.06 if s.bumper_z is None else s.bumper_z


def lin(points: tuple[Pt, ...], y: float) -> float:
    if y <= points[0][0]:
        return points[0][1]
    for (y0, v0), (y1, v1) in zip(points, points[1:], strict=False):
        if y <= y1:
            return v0 + (v1 - v0) * (y - y0) / (y1 - y0)
    return points[-1][1]


def side_x(s: Shape, y: float) -> float:
    start, tip, p = s.front if y < 0 else s.rear
    t = (abs(y) - start) / (s.half_len - start)
    w = s.hw if t <= 0 else tip + (s.hw - tip) * math.sqrt(max(0.0, 1 - t**p))
    for cy in s.wheel_ys:
        w += s.flare * math.exp(-(((y - cy) / (s.arch_r * 1.1)) ** 2))
    return w


def sill_z(s: Shape, y: float) -> float:
    z = s.sill
    for cy in s.wheel_ys:
        dy = abs(y - cy)
        if dy <= s.arch_r:
            z = max(z, s.wheel_r + math.sqrt(s.arch_r**2 - dy * dy))
    return min(z, lin(s.hood, y) - 0.30)


def y_range(s: Shape) -> tuple[float, float]:
    return (
        -s.half_len if s.y_min is None else s.y_min,
        s.half_len if s.y_max is None else s.y_max,
    )


def body_stations(s: Shape) -> list[float]:
    lo, hi = y_range(s)
    ys = [lo, hi]
    ys += [lo + e for e in (0.08, 0.23, 0.43) if lo + e < hi]
    ys += [hi - e for e in (0.08, 0.23, 0.43) if hi - e > lo]
    ys += [lo + (hi - lo) * f for f in (0.3, 0.45, 0.6, 0.72)]
    for cy in s.wheel_ys:
        ys += [cy - s.arch_r - 0.02, cy + s.arch_r + 0.02]
        ys += [cy - s.arch_r * math.cos(math.pi * i / 10) for i in range(11)]
    out: list[float] = []
    for y in sorted(v for v in ys if lo - 1e-6 <= v <= hi + 1e-6):
        if not out or y - out[-1] > 0.012:
            out.append(round(y, 4))
    return out


def _ridge(s: Shape, y: float) -> float:
    t = min(1.0, max(0.0, (-y - 0.7) / 0.9))
    return s.ridge * t * t * (3 - 2 * t)


def body_ring(s: Shape, y: float) -> list[Pt]:
    sw, zt, zb = side_x(s, y), lin(s.hood, y), sill_z(s, y)
    fw = min(0.8 * s.hw, sw - 0.12)
    p4 = max(zt - 0.14, zb + 0.10)
    rg = _ridge(s, y)
    right = [
        (fw, s.floor),
        (fw, zb),
        (sw - 0.05, zb),
        (sw, zb + 0.05),
        (sw, p4),
        (sw - 0.07, zt - 0.04),
        (sw - 0.30, zt),
        ((sw - 0.30) * 0.45, zt + 0.4 * rg + 0.004),
        (0.0, zt + rg + 0.012),
    ]
    return right + [(-x, z) for x, z in reversed(right[:-1])]


def cabin_half(s: Shape, y: float) -> float:
    c = (s.cabin_ys[0] + s.cabin_ys[-1]) / 2
    r = (s.cabin_ys[-1] - s.cabin_ys[0]) / 2
    u = abs(y - c) / r
    return s.cabin_w * (1 - 0.065 * max(0.0, (u - 0.5) / 0.5) ** 1.5)


def cabin_ring(s: Shape, y: float) -> list[Pt]:
    bw, top = cabin_half(s, y), lin(s.roof, y)
    h = top - s.belt
    t1, t2 = s.tumble
    right = [
        (bw, s.belt),
        (bw - 0.02, s.belt + 0.30 * h),
        (bw - t1, s.belt + 0.80 * h),
        (bw - t2, s.belt + 0.97 * h),
        (min(0.18, bw - t2 - 0.05), top),
        (0.0, top + 0.01),
    ]
    return right + [(-x, z) for x, z in reversed(right[:-1])]
