from dataclasses import dataclass
from math import atan2, degrees, hypot

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_geom import CELL, in_crossing
from your_package.bl.osm_plan_index import PolygonIndex, SegmentIndex
from your_package.bl.osm_plan_mounts import Occupancy
from your_package.bl.osm_plan_types import Attach, CrossingPlan, Point, RoadPlan

ARTERIAL = frozenset({"trunk", "primary", "secondary", "tertiary"})
ARTERIAL_MIN_W_M = 7.0
NEAR_M = 250.0
SEED = 20260214


def is_arterial(r: RoadPlan) -> bool:
    return r.kind == "car" and r.highway in ARTERIAL and r.width >= ARTERIAL_MIN_W_M


def unit(dx: float, dy: float) -> Point:
    n = hypot(dx, dy)
    return (dx / n, dy / n) if n > 1e-9 else (1.0, 0.0)


def left_of(t: Point) -> Point:
    return (-t[1], t[0])


def heading_deg(t: Point) -> float:
    """Z rotation that turns the asset's +X (arm, rail) along t."""
    return degrees(atan2(t[1], t[0]))


def polyline_len(pts: tuple[Point, ...]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:], strict=False))


def point_at(pts: tuple[Point, ...], s: float) -> tuple[Point, Point]:
    """(point, tangent) at arc length s, clamped to the ends."""
    acc = 0.0
    for a, b in zip(pts, pts[1:], strict=False):
        seg = hypot(b[0] - a[0], b[1] - a[1])
        if seg > 1e-9 and s <= acc + seg:
            t = unit(b[0] - a[0], b[1] - a[1])
            k = max(0.0, s - acc)
            return (a[0] + t[0] * k, a[1] + t[1] * k), t
        acc += seg
    a, b = pts[-2], pts[-1]
    return b, unit(b[0] - a[0], b[1] - a[1])


def arc_of(pts: tuple[Point, ...], p: Point) -> tuple[float, float]:
    """(distance to the polyline, arc length of the closest point)."""
    best, best_s, acc = 1e9, 0.0, 0.0
    for a, b in zip(pts, pts[1:], strict=False):
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg2 = dx * dx + dy * dy
        k = (
            0.0
            if seg2 < 1e-12
            else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / seg2))
        )
        d = hypot(p[0] - a[0] - k * dx, p[1] - a[1] - k * dy)
        if d < best:
            best, best_s = d, acc + k * hypot(dx, dy)
        acc += hypot(dx, dy)
    return best, best_s


@dataclass(slots=True)
class StreetCtx:
    roads: tuple[RoadPlan, ...]
    crossings: tuple[CrossingPlan, ...]
    cars: SegmentIndex
    polys: PolygonIndex
    oneway: dict[int, bool]
    origin: Point
    occ: Occupancy
    signal_nodes: list[Point]
    out: list[Attach]
    _xcells: dict[tuple[int, int], list[CrossingPlan]]

    def near_origin(self, p: Point, r: float = NEAR_M) -> bool:
        return hypot(p[0] - self.origin[0], p[1] - self.origin[1]) <= r

    def roadway(self, p: Point, margin: float = 0.0) -> bool:
        return self.cars.clearance(p) < margin

    def in_building(self, p: Point, margin: float = 0.0) -> bool:
        if self.polys.containing(p) is not None:
            return True
        if margin <= 0.0:
            return False
        return any(
            self.polys.containing((p[0] + dx * margin, p[1] + dy * margin)) is not None
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )

    def in_crossing_zone(self, p: Point, pad: float) -> bool:
        ci, cj = int(p[0] // CELL), int(p[1] // CELL)
        return any(
            in_crossing(p[0], p[1], c, pad)
            for i in range(ci - 2, ci + 3)
            for j in range(cj - 2, cj + 3)
            for c in self._xcells.get((i, j), ())
        )


def build_ctx(
    roads: tuple[RoadPlan, ...],
    crossings: tuple[CrossingPlan, ...],
    polys: PolygonIndex,
    oneway: dict[int, bool],
    origin: Point,
    taken: tuple[Attach, ...],
    signal_nodes: list[Point],
) -> StreetCtx:
    cars = SegmentIndex()
    for r in roads:
        if r.kind == "car":
            cars.add_polyline(r.points, r.width / 2, r.osm_id)
    xcells: dict[tuple[int, int], list[CrossingPlan]] = {}
    for c in crossings:
        xcells.setdefault((int(c.x // CELL), int(c.y // CELL)), []).append(c)
    occ = Occupancy()
    for a in taken:
        w, d, h = DIMS[a.name]
        occ.add(a.x, a.y, max(w, d) / 2 * a.scale, a.z, a.z + h * a.scale)
    return StreetCtx(roads, crossings, cars, polys, oneway, origin, occ, signal_nodes, [], xcells)
