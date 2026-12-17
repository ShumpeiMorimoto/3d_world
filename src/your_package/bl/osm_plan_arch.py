from math import hypot

from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_lanes import StreetCtx, point_at, polyline_len
from your_package.bl.osm_plan_prop_fit import box_points, commit, fits
from your_package.bl.osm_plan_types import Attach, Point

ARCH = swapped("street_arch")
STREET_NAME = "渋谷センター街"
ARCH_RANGE_M = (15.0, 30.0)
FALLBACK_RANGE_M = (10.0, 20.0)
FALLBACK_BEST_M = 15.0
WALL_NEAR_M = 3.0
STEP_M = 0.5
POST_OFFSET_M = 4.0
POST_W_M = 1.2


def _posts_clear(ctx: StreetCtx, p: Point, t: Point) -> bool:
    side = (-t[1], t[0])
    for k in (-1, 1):
        c = (p[0] + side[0] * k * POST_OFFSET_M, p[1] + side[1] * k * POST_OFFSET_M)
        if any(ctx.in_crossing_zone(q, 0.0) for q in box_points(c, t, POST_W_M, 1.4, 0.0)):
            return False
    return True


def _posts_by_walls(ctx: StreetCtx, p: Point, t: Point) -> bool:
    side = (-t[1], t[0])
    return all(
        ctx.polys.wall_distance(
            (p[0] + side[0] * k * POST_OFFSET_M, p[1] + side[1] * k * POST_OFFSET_M), WALL_NEAR_M
        )
        < WALL_NEAR_M
        for k in (-1, 1)
    )


def _spots(
    ctx: StreetCtx, names: dict[int, str | None], lo: float, hi: float, best: float
) -> list[tuple[float, Point, Point]]:
    out: list[tuple[float, Point, Point]] = []
    for r in ctx.roads:
        if names.get(r.osm_id) != STREET_NAME:
            continue
        for i in range(int(polyline_len(r.points) / STEP_M) + 1):
            p, t = point_at(r.points, i * STEP_M)
            d = hypot(p[0] - ctx.origin[0], p[1] - ctx.origin[1])
            if lo <= d <= hi:
                out.append((abs(d - best), p, t))
    return sorted(out)


def plan_arch(ctx: StreetCtx, names: dict[int, str | None]) -> Attach | None:
    """Posts within WALL_NEAR_M of both walls; none fits on the real street, so fall back."""
    tries = ((*ARCH_RANGE_M, ARCH_RANGE_M[0], True), (*FALLBACK_RANGE_M, FALLBACK_BEST_M, False))
    for lo, hi, best, walls in tries:
        for _, p, t in _spots(ctx, names, lo, hi, best):
            if (
                (not walls or _posts_by_walls(ctx, p, t))
                and _posts_clear(ctx, p, t)
                and fits(ctx, ARCH, p, t, pad=0.3, road=None, gap=0.0, cross=None)
            ):
                return commit(ctx, ARCH, p, t)
    return None
