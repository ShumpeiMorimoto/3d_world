from math import hypot

from your_package.bl.osm_plan_geom import (
    angle_diff_deg,
    dist_point_segment,
    in_crossing,
    seg_angle_deg,
)
from your_package.bl.osm_plan_index import SegmentIndex
from your_package.bl.osm_plan_types import CrossingPlan, Point
from your_package.osm.types import Crossing

SCRAMBLE_R_M = 45.0
WIDTH_SCRAMBLE_M = 9.0
WIDTH_MAIN_M = 5.0
WIDTH_SIDE_M = 3.5
MAIN_HIGHWAYS = frozenset(
    {"trunk", "primary", "secondary", "tertiary", "trunk_link", "primary_link", "secondary_link"}
)
MIN_BAND_M = 3.0
MAX_BAND_M = 80.0
CHORD_DEVIATION_M = 3.0
NODE_ROAD_PAD_M = 2.0
DUP_ANGLE_DEG = 8.0
DUP_CENTER_M = 3.0
DUP_LEN_M = 3.0


def crossing_width(x: float, y: float, highway: str | None, origin: Point) -> float:
    if hypot(x - origin[0], y - origin[1]) <= SCRAMBLE_R_M:
        return WIDTH_SCRAMBLE_M
    return WIDTH_MAIN_M if highway in MAIN_HIGHWAYS else WIDTH_SIDE_M


class _Ctx:
    def __init__(self, cars: SegmentIndex, highways: dict[int, str], origin: Point) -> None:
        self.cars, self.highways, self.origin = cars, highways, origin

    def width_at(self, x: float, y: float) -> float:
        near = self.cars.nearest((x, y))
        hw = self.highways.get(near[3]) if near else None
        return crossing_width(x, y, hw, self.origin)


def _band(a: Point, b: Point, ctx: _Ctx, source: str) -> CrossingPlan | None:
    length = hypot(b[0] - a[0], b[1] - a[1])
    if length < MIN_BAND_M or length > MAX_BAND_M:
        return None
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    return CrossingPlan(mx, my, seg_angle_deg(a, b), length, ctx.width_at(mx, my), source)


def _way_bands(pts: tuple[Point, ...], ctx: _Ctx) -> list[CrossingPlan]:
    a, b = pts[0], pts[-1]
    if all(dist_point_segment(p, a, b) <= CHORD_DEVIATION_M for p in pts):
        one = _band(a, b, ctx, "way")
        return [one] if one else []
    return [x for p, q in zip(pts, pts[1:], strict=False) if (x := _band(p, q, ctx, "way"))]


def _node_band(p: Point, ctx: _Ctx) -> CrossingPlan | None:
    near = ctx.cars.nearest(p)
    if near is None:
        return None
    a, b, half_w, _ = near
    if dist_point_segment(p, a, b) > half_w + NODE_ROAD_PAD_M:
        return None
    ang = seg_angle_deg(a, b) + 90.0
    return CrossingPlan(p[0], p[1], ang, max(2 * half_w, 5.0), ctx.width_at(p[0], p[1]), "node")


def _same_stripes(a: CrossingPlan, b: CrossingPlan) -> bool:
    if angle_diff_deg(a.angle_deg, b.angle_deg) > DUP_ANGLE_DEG:
        return False
    return hypot(a.x - b.x, a.y - b.y) <= DUP_CENTER_M and abs(a.length - b.length) <= DUP_LEN_M


def _merge_duplicates(bands: list[CrossingPlan]) -> list[CrossingPlan]:
    out: list[CrossingPlan] = []
    for c in sorted(bands, key=lambda b: -b.length):
        if not any(_same_stripes(c, k) for k in out):
            out.append(c)
    return out


def plan_crossings(
    crossings: tuple[Crossing, ...],
    cars: SegmentIndex,
    origin: Point = (0.0, 0.0),
    highways: dict[int, str] | None = None,
) -> list[CrossingPlan]:
    ctx = _Ctx(cars, highways or {}, origin)
    bands: list[CrossingPlan] = []
    for c in crossings:
        if c.kind == "footway_crossing" and len(c.points) >= 2:
            bands += _way_bands(c.points, ctx)
    for c in crossings:
        if c.kind != "crossing" or len(c.points) != 1:
            continue
        p = c.points[0]
        if any(in_crossing(p[0], p[1], b, 2.0) for b in bands):
            continue
        band = _node_band(p, ctx)
        if band:
            bands.append(band)
    return _merge_duplicates(bands)
