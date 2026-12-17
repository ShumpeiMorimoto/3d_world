from math import cos, hypot, radians, sin

from your_package.bl.osm_plan_crossings import MAIN_HIGHWAYS
from your_package.bl.osm_plan_index import SegmentIndex
from your_package.bl.osm_plan_types import CrossingPlan, LineDash

STOP_W_M = 0.5
STOP_GAP_M = 1.2
JUNCTION_REACH_M = 25.0
MIN_ROAD_W_M = 7.0


def plan_stop_lines(
    crossings: list[CrossingPlan], cars: SegmentIndex, highways: dict[int, str]
) -> list[LineDash]:
    """Left-hand traffic: the line covers the half of the road the approaching cars use."""
    out: list[LineDash] = []
    for c in crossings:
        near = cars.nearest((c.x, c.y))
        if near is None or highways.get(near[3]) not in MAIN_HIGHWAYS:
            continue
        if 2 * near[2] < MIN_ROAD_W_M:
            continue
        a = radians(c.angle_deg)
        ux, uy = cos(a), sin(a)
        vx, vy = -uy, ux
        for s in (-1.0, 1.0):
            d = c.width / 2 + STOP_GAP_M
            cx = c.x + vx * d * s + ux * s * c.length / 4
            cy = c.y + vy * d * s + uy * s * c.length / 4
            if cars.clearance((cx, cy), near[3]) > JUNCTION_REACH_M:
                continue
            h = max(c.length / 4 - 0.5, 0.5)
            out.append(LineDash(cx - ux * h, cy - uy * h, cx + ux * h, cy + uy * h, STOP_W_M))
    return out


def line_length(d: LineDash) -> float:
    return hypot(d.x1 - d.x0, d.y1 - d.y0)
