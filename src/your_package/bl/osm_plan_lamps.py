import random
from math import hypot

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_edges import arterial_edges
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_lanes import SEED, StreetCtx, heading_deg, unit
from your_package.bl.osm_plan_types import Attach, Point
from your_package.osm.types import Poi

LAMP_STEP_M = (18.0, 22.0)
LAMP_SETBACK_M = 0.7
SHIFTS = (0.0, 3.0, -3.0, 6.0, -6.0)
OSM_LAMP_NEAR_M = 12.0
LAMP = swapped("street_lamp")
H = DIMS[LAMP][2]
ARM_REACH_M = DIMS[LAMP][0]


def _toward_road(ctx: StreetCtx, p: Point) -> Point | None:
    best = ctx.cars.nearest(p)
    if best is None:
        return None
    a, b, _, _ = best
    dx, dy = b[0] - a[0], b[1] - a[1]
    k = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9)))
    return unit(a[0] + dx * k - p[0], a[1] + dy * k - p[1])


def _put(ctx: StreetCtx, p: Point, toward: Point) -> bool:
    if ctx.roadway(p, 0.3) or ctx.in_building(p, 0.8) or ctx.in_crossing_zone(p, 1.5):
        return False
    if not ctx.occ.free(p[0], p[1], 0.4, 0.0, H, 0.8):
        return False
    ctx.occ.add(p[0], p[1], 0.4, 0.0, H)
    ctx.out.append(Attach(LAMP, p[0], p[1], 0.0, heading_deg(toward)))
    return True


def plan_lamps(ctx: StreetCtx, pois: tuple[Poi, ...]) -> None:
    fixed = [q.point for q in pois if q.kind == "street_lamp"]
    for p in fixed:
        toward = _toward_road(ctx, p)
        _put(ctx, p, toward if toward is not None else (1.0, 0.0))
    rng = random.Random(SEED + 2)
    for spot in arterial_edges(ctx, rng, LAMP_STEP_M, LAMP_SETBACK_M):
        away = (-spot.normal[0], -spot.normal[1])
        for sh in SHIFTS:
            p = (spot.point[0] + spot.tangent[0] * sh, spot.point[1] + spot.tangent[1] * sh)
            if any(hypot(p[0] - q[0], p[1] - q[1]) < OSM_LAMP_NEAR_M for q in fixed):
                break
            tip = (p[0] + away[0] * ARM_REACH_M, p[1] + away[1] * ARM_REACH_M)
            if ctx.cars.clearance(p, spot.road.osm_id) < 2.0 or not ctx.roadway(tip):
                continue
            if _put(ctx, p, away):
                break
