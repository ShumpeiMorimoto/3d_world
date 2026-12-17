from math import cos, hypot, radians, sin

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_lanes import (
    NEAR_M,
    StreetCtx,
    arc_of,
    left_of,
    point_at,
    polyline_len,
    unit,
)
from your_package.bl.osm_plan_mounts import rot_for_front
from your_package.bl.osm_plan_types import Attach, CrossingPlan, Point, RoadPlan

SIGNAL_CAR = swapped("signal_car")
SIGNAL_PED = swapped("signal_ped")
NODE_ROAD_M = 14.0
LOOK_M = 22.0
MIN_LEG_M = 6.0
MERGE_DOT = 0.9
POLE_SETBACK_M = 0.9
ARM_REACH_M = DIMS[SIGNAL_CAR][0] - 0.6
FAR_KEEP = 0.4
DEDUPE_M = 5.0
PED_NODE_M = 28.0
PED_SETBACK_M = 0.9
SHIFTS = (0.0, 1.5, 3.0, 4.5)


def _legs(node: Point, ctx: StreetCtx) -> list[tuple[Point, RoadPlan, float, int]]:
    """(unit direction cars come from, road, arc at node, sign along the polyline) per approach."""
    legs: list[tuple[Point, RoadPlan, float, int]] = []
    for r in ctx.roads:
        if r.kind != "car":
            continue
        d, s0 = arc_of(r.points, node)
        if d > NODE_ROAD_M:
            continue
        total = polyline_len(r.points)
        one = ctx.oneway.get(r.osm_id, False)
        for sign in (-1, 1):
            if one and sign == 1:
                continue
            s1 = min(total, max(0.0, s0 + sign * LOOK_M))
            if abs(s1 - s0) < MIN_LEG_M:
                continue
            q, _ = point_at(r.points, s1)
            u = unit(q[0] - node[0], q[1] - node[1])
            legs.append((u, r, s0, sign))
    kept: list[tuple[Point, RoadPlan, float, int]] = []
    for leg in sorted(legs, key=lambda x: -x[1].width):
        if all(leg[0][0] * k[0][0] + leg[0][1] * k[0][1] < MERGE_DOT for k in kept):
            kept.append(leg)
    return kept


def _signal_car(leg: tuple[Point, RoadPlan, float, int], ctx: StreetCtx) -> Attach | None:
    _, road, s0, sign = leg
    for d0 in (2.0 + k for k in range(24)):
        c, t = point_at(road.points, s0 + sign * d0)
        if not ctx.in_crossing_zone(c, 1.8):
            break
    else:
        return None
    for extra in SHIFTS:
        c, t = point_at(road.points, s0 + sign * (d0 + extra))
        out = (t[0] * sign, t[1] * sign)
        lx, ly = left_of((-out[0], -out[1]))
        px, py = (
            c[0] + lx * (road.width / 2 + POLE_SETBACK_M),
            c[1] + ly * (road.width / 2 + POLE_SETBACK_M),
        )
        ax, ay = -lx, -ly
        if ctx.roadway((px, py), 0.3) or ctx.in_building((px, py), 0.6):
            continue
        tip = (px + ax * ARM_REACH_M, py + ay * ARM_REACH_M)
        if not ctx.roadway(tip) or ctx.in_building(tip, 0.3):
            continue
        if any(ctx.in_building((px + ax * k, py + ay * k)) for k in (1.0, 2.0, 3.0)):
            continue
        if any(hypot(px - o.x, py - o.y) < DEDUPE_M for o in ctx.out if o.name == SIGNAL_CAR):
            return None
        if ctx.occ.free(px, py, 0.4, 0.0, DIMS[SIGNAL_CAR][2], 0.4):
            ctx.occ.add(px, py, 0.4, 0.0, DIMS[SIGNAL_CAR][2])
            return Attach(SIGNAL_CAR, px, py, 0.0, rot_for_front(out))
    return None


def _ped_ends(c: CrossingPlan) -> list[tuple[Point, Point, Point]]:
    a = radians(c.angle_deg)
    u, v = (cos(a), sin(a)), (-sin(a), cos(a))
    return [
        ((u[0] * sg, u[1] * sg), (-u[0] * sg, -u[1] * sg), (v[0] * sg, v[1] * sg)) for sg in (1, -1)
    ]


def _signal_ped(c: CrossingPlan, ctx: StreetCtx) -> None:
    for outward, face, side in _ped_ends(c):
        for k in range(14):
            reach = c.length / 2 + PED_SETBACK_M + 0.5 * k
            lat = c.width / 2 - 0.4
            p = (c.x + outward[0] * reach + side[0] * lat, c.y + outward[1] * reach + side[1] * lat)
            if ctx.roadway(p, 0.4) or ctx.in_building(p, 0.5) or ctx.in_crossing_zone(p, 0.2):
                continue
            if ctx.occ.free(p[0], p[1], 0.3, 0.0, DIMS[SIGNAL_PED][2], 0.3):
                ctx.occ.add(p[0], p[1], 0.3, 0.0, DIMS[SIGNAL_PED][2])
                ctx.out.append(Attach(SIGNAL_PED, p[0], p[1], 0.0, rot_for_front(face)))
            break


def plan_signals(ctx: StreetCtx) -> None:
    for i, node in enumerate(ctx.signal_nodes):
        if not ctx.near_origin(node, NEAR_M) and (i * 7919) % 10 >= FAR_KEEP * 10:
            continue
        for leg in _legs(node, ctx):
            a = _signal_car(leg, ctx)
            if a is not None:
                ctx.out.append(a)
    for c in ctx.crossings:
        if not any(hypot(c.x - n[0], c.y - n[1]) <= PED_NODE_M for n in ctx.signal_nodes):
            continue
        if not ctx.near_origin((c.x, c.y), NEAR_M):
            continue
        _signal_ped(c, ctx)
