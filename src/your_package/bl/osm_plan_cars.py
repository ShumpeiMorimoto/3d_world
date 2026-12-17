import random
from dataclasses import dataclass
from math import atan2, ceil, degrees, hypot

from your_package.bl.osm_geo_roads import Z_ROAD
from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import SEDANS, fine_ref, swapped
from your_package.bl.osm_plan_lanes import (
    SEED,
    StreetCtx,
    is_arterial,
    left_of,
    point_at,
    polyline_len,
    unit,
)
from your_package.bl.osm_plan_mounts import rot_for_front
from your_package.bl.osm_plan_types import Attach, Point, RoadPlan

CAR_COUNT = 160
BUS_CHANCE = 0.06
SLOT_STEP_M = 4.5
MIN_ROAD_W_M = 4.5
LANE_W_M = 3.2
CROSSING_PAD_M = 2.0
JUNCTION_MARGIN_M = 0.6
QUEUE_REACH_M = 32.0
CAR_GAP_M = 0.5
BUS = swapped("bus_city")
MIX: dict[str, float] = {
    swapped("taxi_sedan"): 0.30,
    **{fine_ref(n): 0.30 / len(SEDANS) for n in SEDANS},
    swapped("car_van"): 0.15,
    swapped("car_kei"): 0.12,
    swapped("truck_small"): 0.08,
    BUS: 0.05,
}
BUS_ROAD_TURN_DEG = 60.0


@dataclass(frozen=True, slots=True)
class Slot:
    road: RoadPlan
    s: float
    off: float
    sign: int
    weight: float
    bus_ok: bool


def lane_offsets(width: float, oneway: bool) -> list[tuple[float, int]]:
    """(lateral offset to the left of the polyline direction, travel sign) per lane."""
    if oneway:
        n = max(1, int(width / LANE_W_M))
        return [(-width / 2 + (k + 0.5) * width / n, 1) for k in range(n)]
    half = width / 2
    n = max(1, int(half / LANE_W_M))
    out: list[tuple[float, int]] = []
    for k in range(n):
        o = (k + 0.5) * half / n
        out += [(o, 1), (-o, -1)]
    return out


def _turning(pts: tuple[Point, ...]) -> float:
    total = 0.0
    for a, b, c in zip(pts, pts[1:], pts[2:], strict=False):
        d = abs(degrees(atan2(c[1] - b[1], c[0] - b[0]) - atan2(b[1] - a[1], b[0] - a[0]))) % 360
        total += min(d, 360 - d)
    return total


def _bus_road(r: RoadPlan, origin: Point) -> bool:
    if r.highway in ("trunk", "primary", "secondary", "tertiary") and r.width >= 6.0:
        return True
    mid = r.points[len(r.points) // 2]
    west = mid[0] < origin[0] - 10 and mid[1] < origin[1] - 10 and hypot(*mid) < 220
    return west and r.width >= 6.0 and _turning(r.points) >= BUS_ROAD_TURN_DEG


def _slots(ctx: StreetCtx, rng: random.Random) -> list[Slot]:
    out: list[Slot] = []
    for r in ctx.roads:
        if r.kind != "car" or r.width < MIN_ROAD_W_M:
            continue
        total = polyline_len(r.points)
        bus = _bus_road(r, ctx.origin)
        lanes = lane_offsets(r.width, ctx.oneway.get(r.osm_id, False))
        s = rng.uniform(2.0, SLOT_STEP_M)
        while s < total - 2.0:
            p, _ = point_at(r.points, s)
            w = 1.0
            if ctx.near_origin(p):
                w *= 2.0
            if is_arterial(r):
                w *= 2.0
            if r.highway == "service":
                w *= 0.4
            if any(hypot(p[0] - q[0], p[1] - q[1]) < QUEUE_REACH_M for q in ctx.signal_nodes):
                w *= 5.0
            for off, sign in lanes:
                out.append(Slot(r, s, off, sign, w, bus))
            s += SLOT_STEP_M
    return out


def _body(w: float, d: float) -> list[float]:
    r = w / 2
    n = max(2, ceil((d - 2 * r) / r) + 1)
    return [-d / 2 + r + k * (d - 2 * r) / (n - 1) for k in range(n)]


def _fits(ctx: StreetCtx, name: str, c: Point, h: Point, own: int) -> bool:
    w, d, _ = DIMS[name]
    lx, ly = left_of(h)
    steps = max(2, ceil(d / 1.0))
    for i in range(steps + 1):
        a = -d / 2 + d * i / steps
        for lat in (-w / 2, 0.0, w / 2):
            p = (c[0] + h[0] * a + lx * lat, c[1] + h[1] * a + ly * lat)
            if ctx.cars.clearance(p) > -0.05 or ctx.in_building(p):
                return False
            if ctx.cars.clearance(p, own) < JUNCTION_MARGIN_M or ctx.in_crossing_zone(
                p, CROSSING_PAD_M
            ):
                return False
    return True


def _try(ctx: StreetCtx, slot: Slot, name: str) -> Attach | None:
    w, d, h = DIMS[name]
    pts = slot.road.points
    total = polyline_len(pts)
    a, _ = point_at(pts, max(0.0, slot.s - d / 2))
    b, _ = point_at(pts, min(total, slot.s + d / 2))
    t = unit(b[0] - a[0], b[1] - a[1])
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    lx, ly = left_of(t)
    c = (mid[0] + lx * slot.off, mid[1] + ly * slot.off)
    heading = (t[0] * slot.sign, t[1] * slot.sign)
    if not _fits(ctx, name, c, heading, slot.road.osm_id):
        return None
    circles = [(c[0] + heading[0] * a_, c[1] + heading[1] * a_) for a_ in _body(w, d)]
    if not all(ctx.occ.free(x, y, w / 2, 0.0, h, CAR_GAP_M) for x, y in circles):
        return None
    for x, y in circles:
        ctx.occ.add(x, y, w / 2, 0.0, h)
    return Attach(name, c[0], c[1], Z_ROAD, rot_for_front(heading), span=d)


def plan_cars(ctx: StreetCtx, count: int = CAR_COUNT) -> None:
    rng = random.Random(SEED + 1)
    slots = _slots(ctx, rng)
    keyed = sorted(slots, key=lambda sl: -(rng.random() ** (1.0 / sl.weight)))
    quota = {n: round(share * count) for n, share in MIX.items()}
    placed = 0
    for slot in keyed:
        if placed >= count:
            break
        pool = [n for n, q in quota.items() if q > 0 and n != BUS]
        if slot.bus_ok and quota[BUS] > 0 and (rng.random() < BUS_CHANCE or not pool):
            name = BUS
        elif pool:
            name = rng.choices(pool, [quota[n] for n in pool])[0]
        else:
            continue
        car = _try(ctx, slot, name)
        if car is not None:
            quota[name] -= 1
            ctx.out.append(car)
            placed += 1
