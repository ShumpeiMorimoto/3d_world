from collections.abc import Callable
from math import cos, hypot, pi, sin

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_lanes import StreetCtx
from your_package.bl.osm_plan_mounts import rot_for_front
from your_package.bl.osm_plan_types import Attach, Point

GRID_M = 0.6
SEARCH_STEP_M = 1.0
SEARCH_ANGLES = 12


def box_points(c: Point, n: Point, w: float, d: float, pad: float = 0.0) -> list[Point]:
    tx, ty = -n[1], n[0]
    w, d = w + 2 * pad, d + 2 * pad
    nu, nv = max(1, round(w / GRID_M)), max(1, round(d / GRID_M))
    return [
        (
            c[0] + tx * w * (i / nu - 0.5) + n[0] * d * (j / nv - 0.5),
            c[1] + ty * w * (i / nu - 0.5) + n[1] * d * (j / nv - 0.5),
        )
        for i in range(nu + 1)
        for j in range(nv + 1)
    ]


def fits(
    ctx: StreetCtx,
    name: str,
    c: Point,
    n: Point,
    pad: float = 0.25,
    road: float | None = 0.4,
    gap: float = 0.4,
    scale: float = 1.0,
    cross: float | None = 0.8,
) -> bool:
    w, d, h = DIMS[name]
    w, d, h = w * scale, d * scale, h * scale
    for p in box_points(c, n, w, d, pad):
        if ctx.polys.containing(p) is not None:
            return False
        if cross is not None and ctx.in_crossing_zone(p, cross):
            return False
        if road is not None and ctx.roadway(p, road):
            return False
    return ctx.occ.free(c[0], c[1], max(w, d) / 2, 0.0, h, gap)


def commit(ctx: StreetCtx, name: str, c: Point, n: Point, z: float = 0.0) -> Attach:
    w, d, h = DIMS[name]
    a = Attach(name, c[0], c[1], z, rot_for_front(n))
    ctx.occ.add(c[0], c[1], max(w, d) / 2, z, z + h)
    ctx.out.append(a)
    return a


def put(
    ctx: StreetCtx, name: str, c: Point, n: Point, pad: float = 0.25, road: float | None = 0.4
) -> Attach | None:
    return commit(ctx, name, c, n) if fits(ctx, name, c, n, pad, road) else None


def put_near(
    ctx: StreetCtx,
    name: str,
    c: Point,
    face: Callable[[Point], Point],
    reach: float,
    pad: float = 0.25,
) -> Attach | None:
    """Closest free spot to c within `reach`, facing chosen per spot."""
    steps = int(reach / SEARCH_STEP_M)
    for k in range(steps + 1):
        r = k * SEARCH_STEP_M
        for a in range(1 if k == 0 else SEARCH_ANGLES):
            t = 2 * pi * a / SEARCH_ANGLES
            p = (c[0] + r * cos(t), c[1] + r * sin(t))
            got = put(ctx, name, p, face(p), pad)
            if got is not None:
                return got
    return None


def facing(target: Point) -> Callable[[Point], Point]:
    def face(p: Point) -> Point:
        dx, dy = target[0] - p[0], target[1] - p[1]
        n = hypot(dx, dy)
        return (dx / n, dy / n) if n > 1e-9 else (0.0, -1.0)

    return face
