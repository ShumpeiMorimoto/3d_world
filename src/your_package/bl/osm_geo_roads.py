from math import acos, cos, degrees, hypot, radians, sin

from your_package.bl.osm_geo_buf import ChunkedBuf, disc, flat_quad, unit
from your_package.bl.osm_plan_style import (
    CURB_COLOR,
    MARK_COLOR,
    PEDESTRIAN_COLOR,
    ROAD_COLOR,
)
from your_package.bl.osm_plan_types import CrossingPlan, LineDash, RoadPlan

Z_WALK = 0.03
Z_ROAD = 0.06
Z_CURB = 0.08
Z_MARK = 0.10
STRIPE_W_M = 0.45
STRIPE_PITCH_M = 0.9
JOIN_MIN_TURN_DEG = 6.0


def _turn_deg(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float]) -> float:
    ax, ay, la = unit(*p0, *p1)
    bx, by, lb = unit(*p1, *p2)
    return degrees(acos(max(-1.0, min(1.0, ax * bx + ay * by))))


def build_road(road: RoadPlan, out: ChunkedBuf) -> None:
    z, color = (Z_ROAD, ROAD_COLOR) if road.kind == "car" else (Z_WALK, PEDESTRIAN_COLOR)
    half = road.width / 2
    pts = [
        p
        for i, p in enumerate(road.points)
        if i == 0 or hypot(p[0] - road.points[i - 1][0], p[1] - road.points[i - 1][1]) > 0.05
    ]
    for a, b in zip(pts, pts[1:], strict=False):
        ux, uy, length = unit(*a, *b)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        flat_quad(out.at(mx, my), mx, my, ux, uy, length / 2, half, z, color)
    n_seg = 12 if road.width >= 8 else 8
    for i in range(1, len(pts) - 1):
        if _turn_deg(pts[i - 1], pts[i], pts[i + 1]) >= JOIN_MIN_TURN_DEG:
            x, y = pts[i]
            disc(out.at(x, y), x, y, half, z, color, n_seg)


def build_dash(d: LineDash, out: ChunkedBuf) -> None:
    ux, uy, length = unit(d.x0, d.y0, d.x1, d.y1)
    mx, my = (d.x0 + d.x1) / 2, (d.y0 + d.y1) / 2
    flat_quad(out.at(mx, my), mx, my, ux, uy, length / 2, d.width / 2, Z_MARK, MARK_COLOR)


def build_curb(d: LineDash, out: ChunkedBuf) -> None:
    ux, uy, length = unit(d.x0, d.y0, d.x1, d.y1)
    mx, my = (d.x0 + d.x1) / 2, (d.y0 + d.y1) / 2
    flat_quad(out.at(mx, my), mx, my, ux, uy, length / 2, d.width / 2, Z_CURB, CURB_COLOR)


def crossing_stripes(c: CrossingPlan) -> list[tuple[float, float, float, float, float, float]]:
    """(cx, cy, ux, uy, half_len, half_w) per stripe; stripes lie across the walking direction."""
    a = radians(c.angle_deg)
    wx, wy = cos(a), sin(a)
    n = max(1, int((c.length + STRIPE_W_M) // STRIPE_PITCH_M))
    span = (n - 1) * STRIPE_PITCH_M
    out = []
    for k in range(n):
        off = -span / 2 + k * STRIPE_PITCH_M
        out.append((c.x + wx * off, c.y + wy * off, -wy, wx, c.width / 2, STRIPE_W_M / 2))
    return out


def build_stripe(s: tuple[float, float, float, float, float, float], out: ChunkedBuf) -> None:
    cx, cy, ux, uy, half_l, half_w = s
    flat_quad(out.at(cx, cy), cx, cy, ux, uy, half_l, half_w, Z_MARK, MARK_COLOR)
