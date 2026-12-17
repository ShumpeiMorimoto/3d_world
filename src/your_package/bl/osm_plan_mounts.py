from math import atan2, degrees, hypot

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_geom import dist_point_segment, point_in_polygon
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_types import Attach, Point, RoofBox

STANDOFF_M = 0.16
CELL_M = 8.0


def edge_frame(a: Point, b: Point) -> tuple[Point, Point, float]:
    """(tangent, outward normal, length) of a counter-clockwise outline edge."""
    length = hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    return (tx, ty), (ty, -tx), length


def rot_for_front(n: Point) -> float:
    """Z rotation that turns the asset's front (-Y) toward n."""
    return degrees(atan2(n[0], -n[1]))


def footprint(cx: float, cy: float, n: Point, w: float, d: float) -> list[Point]:
    tx, ty = -n[1], n[0]
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append(
            (
                cx + sx * tx * w / 2 + sy * n[0] * d / 2,
                cy + sx * ty * w / 2 + sy * n[1] * d / 2,
            )
        )
    return pts


def sample_points(cx: float, cy: float, n: Point, w: float, d: float) -> list[Point]:
    tx, ty = -n[1], n[0]
    pts = footprint(cx, cy, n, w, d)
    for k in (-0.25, 0.0, 0.25):
        pts.append((cx + tx * w * k, cy + ty * w * k))
    return pts


def wall_attach(
    name: str, a: Point, n: Point, t: Point, u: float, z: float, scale: float = 1.0
) -> tuple[Attach, list[Point]]:
    """Back (+Y) on the wall at distance u from `a`, picture facing outward."""
    w, d, _ = DIMS[name]
    w, d = w * scale, d * scale
    px, py = a[0] + t[0] * u, a[1] + t[1] * u
    off = d / 2 + STANDOFF_M
    cx, cy = px + n[0] * off, py + n[1] * off
    return Attach(name, cx, cy, z, rot_for_front(n), scale), sample_points(cx, cy, n, w, d)


def inside_any(pts: list[Point], polys: PolygonIndex) -> bool:
    return any(polys.containing(p) is not None for p in pts)


def edge_clearance(p: Point, poly: tuple[Point, ...]) -> float:
    n = len(poly)
    return min(dist_point_segment(p, poly[i], poly[(i + 1) % n]) for i in range(n))


def inside_roof(pts: list[Point], poly: tuple[Point, ...], margin: float) -> bool:
    return all(point_in_polygon(p, poly) and edge_clearance(p, poly) >= margin for p in pts)


def hits_roof_box(pts: list[Point], boxes: tuple[RoofBox, ...], margin: float) -> bool:
    return any(
        abs(p[0] - rb.x) <= rb.w / 2 + margin and abs(p[1] - rb.y) <= rb.d / 2 + margin
        for rb in boxes
        for p in pts
    )


class Occupancy:
    """Placed things as (x, y, r, z0, z1); two overlap when circles and z ranges both do."""

    def __init__(self) -> None:
        self._cells: dict[tuple[int, int], list[tuple[float, float, float, float, float]]] = {}

    def _keys(self, x: float, y: float, r: float) -> list[tuple[int, int]]:
        i0, i1 = int((x - r) // CELL_M), int((x + r) // CELL_M)
        j0, j1 = int((y - r) // CELL_M), int((y + r) // CELL_M)
        return [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]

    def free(self, x: float, y: float, r: float, z0: float, z1: float, gap: float = 0.6) -> bool:
        for key in self._keys(x, y, r + gap):
            for ox, oy, orad, oz0, oz1 in self._cells.get(key, ()):
                if hypot(x - ox, y - oy) < r + orad + gap and z0 < oz1 and oz0 < z1:
                    return False
        return True

    def add(self, x: float, y: float, r: float, z0: float, z1: float) -> None:
        for key in self._keys(x, y, r):
            self._cells.setdefault(key, []).append((x, y, r, z0, z1))
