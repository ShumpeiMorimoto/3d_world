from math import hypot

from your_package.bl.osm_plan_index import SegmentIndex
from your_package.bl.osm_plan_types import LineDash, RoadPlan

CURB_W_M = 0.22
PIECE_M = 3.0
MIN_CROSS = 0.3
MIN_WIDTH_M = 4.0


def plan_curbs(roads: list[RoadPlan], cars: SegmentIndex) -> list[LineDash]:
    out: list[LineDash] = []
    for r in roads:
        if r.kind != "car" or r.width < MIN_WIDTH_M:
            continue
        off = r.width / 2 - CURB_W_M / 2
        for a, b in zip(r.points, r.points[1:], strict=False):
            length = hypot(b[0] - a[0], b[1] - a[1])
            if length < 0.3:
                continue
            ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            n = max(1, round(length / PIECE_M))
            for side in (-1.0, 1.0):
                ox, oy = -uy * off * side, ux * off * side
                for k in range(n):
                    t0, t1 = length * k / n, length * (k + 1) / n
                    mid = (a[0] + ux * (t0 + t1) / 2 + ox, a[1] + uy * (t0 + t1) / 2 + oy)
                    if cars.clearance_across(mid, r.osm_id, (ux, uy), MIN_CROSS) < 0.0:
                        continue
                    out.append(
                        LineDash(
                            a[0] + ux * t0 + ox,
                            a[1] + uy * t0 + oy,
                            a[0] + ux * t1 + ox,
                            a[1] + uy * t1 + oy,
                            CURB_W_M,
                        )
                    )
    return out
