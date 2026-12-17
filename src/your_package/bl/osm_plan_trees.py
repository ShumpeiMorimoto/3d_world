import random

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_edges import arterial_edges
from your_package.bl.osm_plan_fine import TREES, fine_ref
from your_package.bl.osm_plan_lanes import SEED, StreetCtx
from your_package.bl.osm_plan_types import Attach, Point
from your_package.osm.types import Poi

TREE_STEP_M = (12.0, 15.0)
TREE_SETBACK_M = 2.2
TRUNK_R_M = 1.0
CROWN_FRAC = 0.75
WIDE_SHARE = 0.6
_RING = (
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
    (0.71, 0.71),
    (0.71, -0.71),
    (-0.71, 0.71),
    (-0.71, -0.71),
)


def crown_r(name: str) -> float:
    w, d, _ = DIMS[name]
    return CROWN_FRAC * max(w, d) / 2


def crown_clear(ctx: StreetCtx, p: Point, r: float) -> bool:
    """The crown circle of radius r touches neither the roadway nor a building."""
    if ctx.roadway(p, r) or ctx.in_building(p):
        return False
    return all(ctx.polys.containing((p[0] + dx * r, p[1] + dy * r)) is None for dx, dy in _RING)


def pick_kind(ctx: StreetCtx, rng: random.Random, p: Point) -> str | None:
    """Widest crown that fits at p (wide is taken only part of the time), None if none fits."""
    fits = [fine_ref(n) for n in reversed(TREES) if crown_clear(ctx, p, crown_r(fine_ref(n)))]
    if not fits:
        return None
    if fits[0] == fine_ref("street_tree_wide") and rng.random() >= WIDE_SHARE:
        fits = fits[1:] or fits
    return fits[0]


def _place(ctx: StreetCtx, rng: random.Random, p: Point) -> bool:
    if ctx.in_crossing_zone(p, 1.5):
        return False
    name = pick_kind(ctx, rng, p)
    if name is None:
        return False
    if not ctx.occ.free(p[0], p[1], TRUNK_R_M, 0.0, DIMS[name][2], 0.5):
        return False
    ctx.occ.add(p[0], p[1], TRUNK_R_M, 0.0, DIMS[name][2])
    ctx.out.append(Attach(name, p[0], p[1], 0.0, rng.uniform(0.0, 360.0)))
    return True


def plan_osm_trees(ctx: StreetCtx, pois: tuple[Poi, ...]) -> int:
    rng = random.Random(SEED + 4)
    return sum(_place(ctx, rng, q.point) for q in pois if q.kind == "tree")


def plan_edge_trees(ctx: StreetCtx, limit: int) -> None:
    """Trees along arterial sidewalks, nearest to the origin first, at most `limit`."""
    rng = random.Random(SEED + 5)
    spots = sorted(
        arterial_edges(ctx, rng, TREE_STEP_M, TREE_SETBACK_M),
        key=lambda sp: (sp.point[0] - ctx.origin[0]) ** 2 + (sp.point[1] - ctx.origin[1]) ** 2,
    )
    placed = 0
    for sp in spots:
        if placed >= limit:
            break
        if ctx.cars.clearance(sp.point, sp.road.osm_id) < 3.0:
            continue
        placed += _place(ctx, rng, sp.point)
