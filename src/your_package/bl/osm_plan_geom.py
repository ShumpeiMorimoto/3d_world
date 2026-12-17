from math import atan2, cos, degrees, hypot, radians, sin

from your_package.bl.osm_plan_types import CrossingPlan, Point

CELL = 32.0


def dist_point_segment(p: Point, a: Point, b: Point) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def point_in_polygon(p: Point, poly: tuple[Point, ...]) -> bool:
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            inside = not inside
    return inside


def bbox(pts: tuple[Point, ...]) -> tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def cells_of(box: tuple[float, float, float, float], pad: float = 0.0) -> list[tuple[int, int]]:
    x0, y0, x1, y1 = box
    i0, i1 = int((x0 - pad) // CELL), int((x1 + pad) // CELL)
    j0, j1 = int((y0 - pad) // CELL), int((y1 + pad) // CELL)
    return [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]


def cell_of(p: Point) -> tuple[int, int]:
    return int(p[0] // CELL), int(p[1] // CELL)


def seg_angle_deg(a: Point, b: Point) -> float:
    return degrees(atan2(b[1] - a[1], b[0] - a[0]))


def angle_diff_deg(a: float, b: float) -> float:
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def polyline_length(pts: tuple[Point, ...]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:], strict=False))


def offset(p: Point, angle_deg: float, dist: float) -> Point:
    a = radians(angle_deg)
    return (p[0] + cos(a) * dist, p[1] + sin(a) * dist)


def in_crossing(x: float, y: float, c: CrossingPlan, pad: float) -> bool:
    a = radians(c.angle_deg)
    ux, uy = cos(a), sin(a)
    dx, dy = x - c.x, y - c.y
    along = dx * ux + dy * uy
    across = -dx * uy + dy * ux
    return abs(along) <= c.length / 2 + pad and abs(across) <= c.width / 2 + pad
