import math

from your_package.bl.jungr_terrain import (
    FALLS_Y,
    HALF,
    river_dx,
    river_x,
    water_half,
    water_z,
)

Vert = tuple[float, float, float]
Mesh = tuple[list[Vert], list[tuple[int, ...]], list[int]]
STEP = 2.0
LIP = FALLS_Y - 3.0
CREST = FALLS_Y + 1.95
FALL_HALF = 2.5
EDGE = 1.0


def _row(y: float, h: float, z: float, cuts: tuple[float, ...]) -> list[Vert]:
    n = math.hypot(1.0, river_dx(y))
    nx, ny = 1.0 / n, -river_dx(y) / n
    cx = river_x(y)
    return [(cx + nx * h * c, y + ny * h * c, z) for c in cuts]


def _strip(rows: list[list[Vert]], tiers: list[int]) -> Mesh:
    verts = [v for r in rows for v in r]
    w = len(rows[0])
    faces: list[tuple[int, ...]] = []
    tl: list[int] = []
    for i in range(len(rows) - 1):
        for j in range(w - 1):
            a = i * w + j
            faces.append((a, a + 1, a + w + 1, a + w))
            tl.append(tiers[j])
    return verts, faces, tl


def _bands(z_lo: float, pool_z: float) -> list[Mesh]:
    spec = (
        (3.0, 0.0, 0.0, 0.0, 1.0, 8),
        (1.0, -1.6, 0.12, 0.0, 0.85, 6),
        (0.7, 0.2, 0.2, 0.1, 1.0, 6),
        (1.2, 1.5, 0.14, 0.0, 0.6, 6),
        (0.5, -0.6, 0.3, 0.45, 1.0, 7),
        (0.8, 1.9, 0.3, 0.5, 1.0, 6),
        (2.2, 0.0, 0.4, 0.78, 1.0, 3),
        (0.4, -2.0, 0.35, 0.2, 0.7, 7),
    )
    out: list[Mesh] = []
    for half, xoff, off, t0, t1, tier in spec:
        rows = []
        n = 4
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            y = LIP - 0.5 - off - 1.6 * t**1.5
            z = z_lo + (pool_z + 0.12 - z_lo) * t
            h = half * (1.0 + 0.2 * t)
            rows.append(_row(y, h, z, tuple(c + xoff / h for c in (-1.0, -0.33, 0.33, 1.0))))
        out.append(_strip(rows, [tier, tier, tier]))
    return out


def _disc(cx: float, cy: float, z: float, rx: float, ry: float, tier: int, k: int) -> Mesh:
    verts: list[Vert] = [(cx, cy, z)]
    n = 8
    for i in range(n):
        a = 2 * math.pi * i / n
        j = 1.0 + 0.22 * math.sin(k * 2.7 + i * 1.9)
        verts.append((cx + rx * j * math.cos(a), cy + ry * j * math.sin(a), z))
    faces: list[tuple[int, ...]] = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return verts, faces, [tier] * n


def _ring(cx: float, cy: float, z: float, r0: float, r1: float, tier: int) -> Mesh:
    n = 14
    verts: list[Vert] = []
    for r in (r0, r1):
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((cx + r * 1.15 * math.cos(a), cy + r * math.sin(a), z))
    faces: list[tuple[int, ...]] = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces, [tier] * n


def _foam(z: float) -> list[Mesh]:
    cx, cy = river_x(LIP - 1.4), LIP - 2.4
    out = [_disc(cx, cy, z, 3.4, 2.4, 6, 0)]
    for k, (dx, dy, r) in enumerate(
        (
            (-1.6, 0.4, 1.3),
            (1.5, 0.2, 1.5),
            (0.1, -0.9, 1.7),
            (-2.4, -1.3, 0.9),
            (2.5, -1.1, 1.0),
            (0.2, 0.8, 1.1),
        )
    ):
        out.append(_disc(cx + dx, cy + dy, z + 0.04 + 0.015 * k, r, r * 0.8, 6, k + 1))
    out.append(_ring(cx, cy - 0.3, z - 0.01, 4.0, 4.4, 8))
    out.append(_ring(cx, cy - 0.5, z - 0.01, 5.3, 5.65, 8))
    return out


def _streaks(y_lo: float, y_hi: float, z_of) -> list[Mesh]:
    out: list[Mesh] = []
    y, k = y_lo, 0
    while y < y_hi:
        ln = 8.0 + (k * 5) % 9
        off = (((k * 37) % 100) / 100.0 - 0.5) * 1.1
        wd = 0.35 + ((k * 13) % 7) * 0.07
        rows = []
        m = 6
        for i in range(m + 1):
            yy = y + ln * i / m
            h = water_half(yy)
            taper = math.sin(math.pi * i / m) ** 0.6
            n = math.hypot(1.0, river_dx(yy))
            cx = river_x(yy) + off * h / n
            rows.append(
                [
                    (cx - wd * taper - 0.02, yy, z_of(yy) + 0.05),
                    (cx + wd * taper + 0.02, yy, z_of(yy) + 0.05),
                ]
            )
        out.append(_strip(rows, [5]))
        y += ln + 3.0 + (k * 7) % 5
        k += 1
    return out


def river_meshes(ledge_z: float) -> list[Mesh]:
    cuts = (-1.0, -0.78, -0.5, -0.15, 0.15, 0.5, 0.78, 1.0)
    tiers = [4, 1, 0, 9, 0, 1, 4]
    down = [
        _row(y, water_half(y) + EDGE, water_z(y), cuts)
        for y in _range(-HALF - 5.0, LIP - 0.5, STEP)
    ]
    up = [_row(y, water_half(y) + EDGE, water_z(y), cuts) for y in _range(CREST, HALF + 5.0, STEP)]
    z_lo, z_hi = ledge_z + 1.2 + 0.14, ledge_z + 3.4 + 0.06
    ramp = [
        _row(y, FALL_HALF, z_lo + (z_hi - z_lo) * (y - LIP) / (CREST - LIP), (-1.0, 0.0, 1.0))
        for y in (LIP, (LIP + CREST) / 2, CREST)
    ]
    pool_z = water_z(FALLS_Y - 6.0)
    return [
        _strip(down, tiers),
        _strip(up, tiers),
        _strip(ramp, [2, 2]),
        *_bands(z_lo, pool_z),
        *_foam(pool_z + 0.05),
        *_streaks(-HALF + 2.0, FALLS_Y - 16.0, water_z),
        *_streaks(FALLS_Y + 6.0, HALF - 6.0, water_z),
    ]


def _range(a: float, b: float, step: float) -> list[float]:
    n = max(1, round((b - a) / step))
    return [a + (b - a) * i / n for i in range(n + 1)]
