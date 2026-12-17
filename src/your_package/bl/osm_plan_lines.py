from math import hypot

from your_package.bl.osm_plan_geom import in_crossing
from your_package.bl.osm_plan_index import SegmentIndex
from your_package.bl.osm_plan_types import CrossingPlan, LineDash, RoadPlan

MAJOR = frozenset({"trunk", "primary", "secondary", "tertiary", "trunk_link", "primary_link"})
DASH_ON_M = 3.0
DASH_OFF_M = 4.0
LINE_W_M = 0.18
CENTER_MIN_WIDTH = 7.0
LANES_MIN_WIDTH = 11.0
JUNCTION_PAD_M = 1.2
CROSSING_PAD_M = 1.5


def _dashes(
    road: RoadPlan, offset: float, blocked: SegmentIndex, crossings: list[CrossingPlan]
) -> list[LineDash]:
    out: list[LineDash] = []
    pos = 0.0
    period = DASH_ON_M + DASH_OFF_M
    for a, b in zip(road.points, road.points[1:], strict=False):
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg = hypot(dx, dy)
        if seg < 1e-6:
            continue
        ux, uy = dx / seg, dy / seg
        nx, ny = -uy, ux
        k = int(pos // period)
        while k * period < pos + seg:
            s0 = max(k * period, pos) - pos
            s1 = min(k * period + DASH_ON_M, pos + seg) - pos
            k += 1
            if s1 - s0 < 0.8:
                continue
            m = (s0 + s1) / 2
            mx, my = a[0] + ux * m + nx * offset, a[1] + uy * m + ny * offset
            if blocked.clearance((mx, my), road.osm_id) <= JUNCTION_PAD_M:
                continue
            if any(in_crossing(mx, my, c, CROSSING_PAD_M) for c in crossings):
                continue
            out.append(
                LineDash(
                    a[0] + ux * s0 + nx * offset,
                    a[1] + uy * s0 + ny * offset,
                    a[0] + ux * s1 + nx * offset,
                    a[1] + uy * s1 + ny * offset,
                    LINE_W_M,
                )
            )
        pos += seg
    return out


def plan_lines(
    roads: list[RoadPlan], crossings: list[CrossingPlan], blocked: SegmentIndex
) -> list[LineDash]:
    out: list[LineDash] = []
    for r in roads:
        if r.kind != "car" or r.highway not in MAJOR or r.width < CENTER_MIN_WIDTH:
            continue
        offsets = [0.0]
        if r.width >= LANES_MIN_WIDTH:
            offsets += [-r.width / 4, r.width / 4]
        for off in offsets:
            out += _dashes(r, off, blocked, crossings)
    return out
