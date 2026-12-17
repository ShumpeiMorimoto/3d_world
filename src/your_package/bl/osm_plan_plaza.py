from collections.abc import Callable
from math import cos, hypot, radians, sin

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_index import SegmentIndex
from your_package.bl.osm_plan_lanes import StreetCtx, unit
from your_package.bl.osm_plan_prop_fit import facing, put_near
from your_package.bl.osm_plan_types import Attach, Point
from your_package.osm.types import Poi

HACHIKO = "忠犬ハチ公像"
BENCH = swapped("bench_plaza")
PLANTER = swapped("planter_ring")
BOLLARD = swapped("bollard")
POLICE_BOX = swapped("police_box")
SUBWAY_ENTRANCE = swapped("subway_entrance")
INFO_BOARD = swapped("info_board")
POLICE_REACH_M = 25.0
ENTRANCE_REACH_M = 10.0
FRONT_PROBE_M = (0.8, 1.8, 2.8)
FRONT_TURNS_DEG = (0, 90, -90, 45, -45, 135, -135, 180)
BENCH_RING = (
    (6.5, -55),
    (6.5, 55),
    (6.5, -125),
    (6.5, 125),
    (9.5, -90),
    (9.5, 90),
    (13.0, -40),
    (13.0, 40),
    (13.0, -150),
    (13.0, 150),
)
PLANTERS = ((8.0, 180), (11.0, 140), (11.0, -140), (16.0, 115), (16.0, -115), (17.0, 180))
BOLLARD_ARC = tuple((13.0, a) for a in range(-80, 81, 20))


def walk_facing(ctx: StreetCtx) -> Callable[[Point], Point]:
    idx = SegmentIndex()
    for r in ctx.roads:
        idx.add_polyline(r.points, r.width / 2, r.osm_id)
    fallback = facing(ctx.origin)

    def face(p: Point) -> Point:
        best = idx.nearest(p)
        if best is None:
            return fallback(p)
        a, b, _, _ = best
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = max(
            0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9))
        )
        fx, fy = a[0] + dx * k - p[0], a[1] + dy * k - p[1]
        return unit(fx, fy) if hypot(fx, fy) > 0.5 else fallback(p)

    return face


def open_front(
    ctx: StreetCtx, face: Callable[[Point], Point], name: str
) -> Callable[[Point], Point]:
    """Turn the opening away from a wall or a car lane just in front of it."""
    w, d, _ = DIMS[name]

    def clear(p: Point, n: Point) -> bool:
        t = (-n[1], n[0])
        for k in FRONT_PROBE_M:
            for s in (-w / 3, 0.0, w / 3):
                q = (p[0] + n[0] * (d / 2 + k) + t[0] * s, p[1] + n[1] * (d / 2 + k) + t[1] * s)
                if ctx.polys.containing(q) is not None or ctx.roadway(q, 0.0):
                    return False
        return True

    def pick(p: Point) -> Point:
        n = face(p)
        for deg in FRONT_TURNS_DEG:
            m = _polar((0.0, 0.0), n, 1.0, deg)
            if clear(p, m):
                return m
        return n

    return pick


def _polar(c: Point, toward: Point, r: float, deg: float) -> Point:
    a = radians(deg)
    bx, by = toward
    return (c[0] + r * (bx * cos(a) - by * sin(a)), c[1] + r * (bx * sin(a) + by * cos(a)))


def _statue_set(ctx: StreetCtx, statue: Attach) -> None:
    c = (statue.x, statue.y)
    toward = unit(ctx.origin[0] - c[0], ctx.origin[1] - c[1])
    for r, deg in BENCH_RING:
        put_near(ctx, BENCH, _polar(c, toward, r, deg), facing(c), 2.5)
    for r, deg in PLANTERS:
        put_near(ctx, PLANTER, _polar(c, toward, r, deg), facing(c), 3.0)
    for r, deg in BOLLARD_ARC:
        put_near(ctx, BOLLARD, _polar(c, toward, r, deg), facing(c), 1.5)
    put_near(ctx, INFO_BOARD, _polar(c, toward, 9.0, 150), facing(ctx.origin), 4.0)


def _flank(ctx: StreetCtx, a: Attach, face: Callable[[Point], Point]) -> None:
    n = face((a.x, a.y))
    side = (-n[1], n[0])
    for k in (-1, 1):
        p = (a.x + n[0] * 3.2 + side[0] * k * 2.6, a.y + n[1] * 3.2 + side[1] * k * 2.6)
        put_near(ctx, BOLLARD, p, face, 1.2)


def plan_plaza(ctx: StreetCtx, pois: tuple[Poi, ...]) -> None:
    face = walk_facing(ctx)
    for q in pois:
        if q.kind == "artwork" and q.name == HACHIKO:
            got = put_near(ctx, "dog_statue", q.point, facing(ctx.origin), 4.0)
            if got is not None:
                _statue_set(ctx, got)
    for q in pois:
        if q.kind == "police" and ctx.near_origin(q.point):
            got = put_near(ctx, POLICE_BOX, q.point, face, POLICE_REACH_M)
            if got is not None:
                _flank(ctx, got, face)
    for q in pois:
        if q.kind == "subway_entrance" and ctx.near_origin(q.point):
            mouth = open_front(ctx, face, SUBWAY_ENTRANCE)
            got = put_near(ctx, SUBWAY_ENTRANCE, q.point, mouth, ENTRANCE_REACH_M)
            if got is not None and ctx.near_origin(q.point, 120.0):
                _flank(ctx, got, mouth)
    for q in pois:
        if q.kind in ("bench", "bollard") and ctx.near_origin(q.point):
            name = BENCH if q.kind == "bench" else BOLLARD
            put_near(ctx, name, q.point, face, 2.0)
