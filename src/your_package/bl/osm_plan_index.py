from math import hypot

from your_package.bl.osm_plan_geom import (
    bbox,
    cell_of,
    cells_of,
    dist_point_segment,
    point_in_polygon,
)
from your_package.bl.osm_plan_types import Point


class SegmentIndex:
    """Grid index over polyline segments, each with a half width and an owner id."""

    def __init__(self, reach: float = 10.0) -> None:
        self._reach = reach
        self._cells: dict[tuple[int, int], list[tuple[Point, Point, float, int]]] = {}

    def add_polyline(self, pts: tuple[Point, ...], half_w: float, owner: int) -> None:
        for a, b in zip(pts, pts[1:], strict=False):
            item = (a, b, half_w, owner)
            for c in cells_of(bbox((a, b)), half_w + self._reach):
                self._cells.setdefault(c, []).append(item)

    def clearance(self, p: Point, skip_owner: int | None = None) -> float:
        """Distance from p to the nearest ribbon edge (negative inside a ribbon)."""
        best = 1e9
        for a, b, hw, owner in self._cells.get(cell_of(p), ()):
            if owner == skip_owner:
                continue
            best = min(best, dist_point_segment(p, a, b) - hw)
        return best

    def clearance_across(
        self, p: Point, skip_owner: int, direction: Point, min_cross: float
    ) -> float:
        """Like clearance, but ignores ribbons running within asin(min_cross) of `direction`."""
        best = 1e9
        for a, b, hw, owner in self._cells.get(cell_of(p), ()):
            if owner == skip_owner:
                continue
            ex, ey = b[0] - a[0], b[1] - a[1]
            el = hypot(ex, ey)
            if el < 1e-6 or abs(ex * direction[1] - ey * direction[0]) / el < min_cross:
                continue
            best = min(best, dist_point_segment(p, a, b) - hw)
        return best

    def nearest(self, p: Point) -> tuple[Point, Point, float, int] | None:
        best: tuple[Point, Point, float, int] | None = None
        best_d = 1e9
        for a, b, hw, owner in self._cells.get(cell_of(p), ()):
            d = dist_point_segment(p, a, b)
            if d < best_d:
                best, best_d = (a, b, hw, owner), d
        return best


class PolygonIndex:
    def __init__(self, polys: list[tuple[int, tuple[Point, ...]]]) -> None:
        self._cells: dict[tuple[int, int], list[tuple[int, tuple[Point, ...]]]] = {}
        self._polys = polys
        for oid, poly in polys:
            for c in cells_of(bbox(poly)):
                self._cells.setdefault(c, []).append((oid, poly))

    def containing(self, p: Point) -> int | None:
        for oid, poly in self._cells.get(cell_of(p), ()):
            if point_in_polygon(p, poly):
                return oid
        return None

    def wall_distance(self, p: Point, reach: float) -> float:
        """Distance to the nearest building wall, or `reach` when none is closer."""
        seen: set[int] = set()
        best = reach
        for dx, dy in ((0, 0), (reach, 0), (-reach, 0), (0, reach), (0, -reach)):
            for oid, poly in self._cells.get(cell_of((p[0] + dx, p[1] + dy)), ()):
                if oid in seen:
                    continue
                seen.add(oid)
                n = len(poly)
                for i in range(n):
                    best = min(best, dist_point_segment(p, poly[i], poly[(i + 1) % n]))
        return best

    def edge_touch_fraction(self, a: Point, b: Point, owner: int, tol: float) -> float:
        """Share of samples along a-b lying on a parallel edge of another polygon."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        if length < 1e-6:
            return 0.0
        hits = 0
        samples = 5
        for k in range(samples):
            t = (k + 0.5) / samples
            p = (a[0] + dx * t, a[1] + dy * t)
            if self._touches(p, (dx / length, dy / length), owner, tol):
                hits += 1
        return hits / samples

    def _touches(self, p: Point, d: Point, owner: int, tol: float) -> bool:
        for oid, poly in self._cells.get(cell_of(p), ()):
            if oid == owner:
                continue
            n = len(poly)
            for i in range(n):
                a, b = poly[i], poly[(i + 1) % n]
                if dist_point_segment(p, a, b) > tol:
                    continue
                ex, ey = b[0] - a[0], b[1] - a[1]
                el = hypot(ex, ey)
                if el > 1e-6 and abs((ex * d[0] + ey * d[1]) / el) > 0.94:
                    return True
        return False
