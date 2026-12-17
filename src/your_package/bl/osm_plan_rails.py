import random

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_edges import arterial_edges
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_lanes import SEED, StreetCtx, heading_deg
from your_package.bl.osm_plan_types import Attach, Point

GUARD_RAIL = swapped("guard_rail")
PIECE_M = 2.0
SETBACK_M = 0.5
CORNER_CLEAR_M = 2.5
RUN_ON_M = (30.0, 90.0)
RUN_OFF_M = (8.0, 25.0)
H = DIMS[GUARD_RAIL][2]


def _ok(ctx: StreetCtx, spot_road: int, c: Point, t: Point) -> bool:
    for k in (-1.0, 0.0, 1.0):
        p = (c[0] + t[0] * k, c[1] + t[1] * k)
        if ctx.roadway(p, 0.25) or ctx.in_building(p, 0.3) or ctx.in_crossing_zone(p, 1.0):
            return False
        if ctx.cars.clearance(p, spot_road) < CORNER_CLEAR_M:
            return False
    return ctx.occ.free(c[0], c[1], PIECE_M / 2, 0.0, H, 0.0)


def plan_rails(ctx: StreetCtx, limit: int) -> None:
    """Rails in runs along arterial edges, nearest to the origin first, at most `limit` pieces."""
    rng = random.Random(SEED + 3)
    pieces: list[tuple[float, Attach]] = []
    cur: tuple[int, int] | None = None
    on, left = True, 0.0
    for spot in arterial_edges(ctx, rng, (PIECE_M, PIECE_M), SETBACK_M):
        key = (id(spot.road), spot.side)
        if key != cur:
            cur, on, left = key, True, rng.uniform(*RUN_ON_M)
        left -= PIECE_M
        if left <= 0:
            on = not on
            left = rng.uniform(*(RUN_ON_M if on else RUN_OFF_M))
        if on and _ok(ctx, spot.road.osm_id, spot.point, spot.tangent):
            d = (spot.point[0] - ctx.origin[0]) ** 2 + (spot.point[1] - ctx.origin[1]) ** 2
            a = Attach(
                GUARD_RAIL,
                spot.point[0],
                spot.point[1],
                0.0,
                heading_deg(spot.tangent),
                span=PIECE_M,
                along_x=True,
            )
            pieces.append((d, a))
    pieces.sort(key=lambda x: x[0])
    for _, a in pieces[:limit]:
        ctx.out.append(a)
    for _, a in pieces[:limit]:
        ctx.occ.add(a.x, a.y, PIECE_M / 2, 0.0, H)
