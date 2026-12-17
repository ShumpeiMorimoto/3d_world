import math

from your_package.bl.cove_heights import Pad
from your_package.bl.cove_place import Layout
from your_package.bl.cove_terrain import (
    BAY,
    BAY_R,
    BEACH_W,
    PLATEAU_Z,
    TERRACE_END_Z,
    TERRACE_W,
    bay_distance,
    coast_distance,
)
from your_package.bl.cove_types import Item, axis_rot, face_rot
from your_package.bl.footprint import Box

STAIR_UNITS = 3
STAIR_RISE = 3.2
STAIR_RUN = 5.0
STAIR_PHI = 152.0
RAVINE_DEPTH = 7.0
RAVINE_WIDTH = 6.4
FORT_PAD = (44.0, 30.0)
TIP_EDGE = 9.0
CANNON_U = (6.4, 7.7, 9.0, 10.3)
YARD = (38.0, 20.0)


SCAN = 2.5


def _plateau_points(L: Layout, east: bool) -> list[tuple[float, float, float]]:
    out: list[tuple[float, float, float]] = []
    x0, x1 = (0.0, 135.0) if east else (-135.0, 0.0)
    ix = int(x0 / SCAN)
    while ix * SCAN <= x1:
        x = ix * SCAN
        iy = int(-135.0 / SCAN)
        while iy * SCAN < -45.0:
            y = iy * SCAN
            if L.h(x, y) > PLATEAU_Z - 2.5:
                out.append((x, y, min(bay_distance(x, y), coast_distance(x, y))))
            iy += 1
        ix += 1
    return out


def fort_site(L: Layout) -> tuple[float, float]:
    x, y, _ = max(_plateau_points(L, east=False), key=lambda p: p[2])
    return x, y


def lighthouse_site(L: Layout) -> tuple[float, float]:
    pts = [p for p in _plateau_points(L, east=True) if p[2] >= TIP_EDGE]
    x, y, _ = max(pts, key=lambda p: math.hypot(p[0] - BAY[0], p[1] - BAY[1]))
    return x, y


def _local(
    c: tuple[float, float], f: tuple[float, float], u: float, v: float
) -> tuple[float, float]:
    return c[0] - f[1] * u - f[0] * v, c[1] + f[0] * u - f[1] * v


def plan_fort(L: Layout) -> tuple[float, float, float]:
    cx, cy = fort_site(L)
    fx, fy = 0.0 - cx, (cy - 30.0) - cy
    n = math.hypot(fx, fy)
    f = (fx / n, fy / n)
    rot = face_rot(*f)
    px, py = _local((cx, cy), f, 0.0, 6.0)
    L.pads.append(Pad(px, py, FORT_PAD[0], FORT_PAD[1], rot, round(L.h(cx, cy), 2), blend=4.0))
    L.no_go.append(Box(px, py, rot, FORT_PAD[0] + 2.0, FORT_PAD[1] + 2.0))
    yx, yy = _local((cx, cy), f, 0.0, 9.0)
    L.yards.append((round(yx, 2), round(yy, 2), round(rot, 1), YARD[0], YARD[1]))

    def at(u: float, v: float) -> tuple[float, float]:
        return _local((cx, cy), f, u, v)

    def put(name: str, u: float, v: float, r: float, **kw: float) -> None:
        x, y = at(u, v)
        L.add(Item(name, round(x, 2), round(y, 2), round(rot + r, 1), **kw), disc=1.0)

    put("fort_gate", 0.0, 0.0, 0.0)
    for s in (-1, 1):
        put("fort_wall", s * 8.1, 0.0, 0.0)
        put("fort_tower", s * 14.35, 0.0, 0.0)
        for k in range(2):
            put("fort_wall", s * 14.35, 6.3 + 6.0 * k, 90.0)
        put("flag_pole", s * 5.8, 4.0, 0.0)
    for s in (-1, 1):
        for u in CANNON_U:
            put("cannon", s * u, 2.4, 0.0)
    put("cargo_pile", -6.0, 10.0, 0.0)
    put("crate", -3.2, 9.0, 20.0)
    put("barrel", 6.0, 9.0, 0.0)
    put("barrel", 7.2, 9.8, 40.0)
    put("campfire", 0.0, 12.0, 0.0)
    return cx, cy, rot


def plan_lighthouse(L: Layout) -> tuple[float, float]:
    x, y = lighthouse_site(L)
    z = round(L.h(x, y), 2)
    item = Item("lighthouse", round(x, 2), round(y, 2), face_rot(x - BAY[0], y - BAY[1]) + 180.0)
    L.pads.append(Pad(x, y, 13.0, 13.0, 0.0, z, blend=3.5))
    L.add(item)
    L.add(Item("flag_pole", round(x + 7.0, 2), round(y - 3.0, 2), 0.0), disc=0.8)
    return x, y


def plan_stairs(L: Layout) -> tuple[float, float]:
    p = math.radians(STAIR_PHI)
    d = (math.cos(p), math.sin(p))
    r0 = BAY_R + BEACH_W + TERRACE_W - 2.0
    z0 = TERRACE_END_Z
    rot = face_rot(-d[0], -d[1])
    for k in range(STAIR_UNITS):
        c = r0 + STAIR_RUN * (k + 0.5)
        item = Item(
            "cliff_stairs",
            round(BAY[0] + c * d[0], 2),
            round(BAY[1] + c * d[1], 2),
            round(rot, 1),
            z=round(z0 + STAIR_RISE * k, 2),
        )
        L.add(item)
    mid = r0 + STAIR_RUN * STAIR_UNITS / 2
    length = STAIR_RUN * STAIR_UNITS
    pad = Pad(
        BAY[0] + mid * d[0],
        BAY[1] + mid * d[1],
        4.6,
        length,
        rot,
        z0,
        z0 + STAIR_RISE * STAIR_UNITS,
        blend=1.5,
    )
    L.pads.append(pad)
    top = r0 + length
    return BAY[0] + top * d[0], BAY[1] + top * d[1]


def plan_bridge(L: Layout, start: tuple[float, float], goal: tuple[float, float]) -> None:
    mx, my = (start[0] + goal[0]) / 2, (start[1] + goal[1]) / 2
    best = (float(mx), float(my))
    for k in range(41):
        t = 0.3 + 0.4 * k / 40
        px, py = start[0] + (goal[0] - start[0]) * t, start[1] + (goal[1] - start[1]) * t
        if abs(L.h(px, py) - PLATEAU_Z) < 1.2 and coast_distance(px, py) > 25.0:
            best = (float(px), float(py))
            break
    rot = axis_rot(goal[0] - start[0], goal[1] - start[1])
    z = round(PLATEAU_Z, 2)
    L.pads.append(
        Pad(best[0], best[1], RAVINE_WIDTH, 70.0, rot, z - RAVINE_DEPTH, blend=2.5, cut=True)
    )
    ux, uy = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for s_ in (-1, 1):
        ex, ey = best[0] + s_ * ux * 4.9, best[1] + s_ * uy * 4.9
        L.pads.append(Pad(ex, ey, 2.4, 3.4, rot, z, blend=1.5))
    item = Item("bridge_wood", round(best[0], 2), round(best[1], 2), round(rot, 1), z=z)
    L.add(item)
    L.no_go.append(Box(best[0], best[1], rot, RAVINE_WIDTH + 4.0, 70.0))
