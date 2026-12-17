import random
from math import hypot

from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import SWAP, swapped
from your_package.bl.osm_plan_lanes import SEED, StreetCtx
from your_package.bl.osm_plan_mounts import edge_frame, wall_attach
from your_package.bl.osm_plan_prop_fit import commit, fits
from your_package.bl.osm_plan_types import Attach, BuildingPlan, Point
from your_package.osm.types import Poi

REACH_M = 200.0
QUOTA = {"vending": 22, "utility_box": 16, "bike_rack": 12}
OSM_WALL_REACH_M = 8.0
EDGE_MARGIN_M = 0.6
Wall = tuple[Point, Point, Point, float]


def _street_walls(buildings: tuple[BuildingPlan, ...], ctx: StreetCtx) -> list[Wall]:
    walls: list[Wall] = []
    for b in buildings:
        if not b.drawn or not ctx.near_origin(b.outline[0], REACH_M):
            continue
        n = len(b.outline)
        for i, role in enumerate(b.roles):
            if role != "street":
                continue
            a, c = b.outline[i], b.outline[(i + 1) % n]
            t, nrm, length = edge_frame(a, c)
            if length >= 2.5:
                walls.append((a, t, nrm, length))
    return walls


def _try(ctx: StreetCtx, name: str, wall: Wall, u: float) -> Attach | None:
    a, t, n, length = wall
    w = DIMS[name][0]
    if u < w / 2 + EDGE_MARGIN_M or u > length - w / 2 - EDGE_MARGIN_M:
        return None
    att, _ = wall_attach(name, a, n, t, u, 0.0)
    c = (att.x, att.y)
    if not fits(ctx, name, c, n, pad=0.0, road=0.4, gap=0.3):
        return None
    return commit(ctx, name, c, n)


def _vending_name(rng: random.Random) -> str:
    return rng.choice((swapped("vending_a"), swapped("vending_b")))


def _osm_vending(
    ctx: StreetCtx, rng: random.Random, walls: list[Wall], pois: tuple[Poi, ...]
) -> int:
    placed = 0
    for q in pois:
        if q.kind != "vending_machine" or not ctx.near_origin(q.point):
            continue
        best: tuple[float, Wall, float] | None = None
        for wall in walls:
            a, t, _, length = wall
            u = max(0.0, min(length, (q.point[0] - a[0]) * t[0] + (q.point[1] - a[1]) * t[1]))
            d = hypot(a[0] + t[0] * u - q.point[0], a[1] + t[1] * u - q.point[1])
            if d < OSM_WALL_REACH_M and (best is None or d < best[0]):
                best = (d, wall, u)
        if best is not None and _try(ctx, _vending_name(rng), best[1], best[2]) is not None:
            placed += 1
    return placed


def plan_sidewalk_props(
    ctx: StreetCtx, buildings: tuple[BuildingPlan, ...], pois: tuple[Poi, ...]
) -> None:
    rng = random.Random(SEED + 9)
    walls = _street_walls(buildings, ctx)
    left = dict(QUOTA)
    left["vending"] -= _osm_vending(ctx, rng, walls, pois)
    spots = [(w, rng.uniform(0.0, w[3])) for w in walls for _ in range(2)]
    rng.shuffle(spots)
    for wall, u in spots:
        kinds = [k for k, v in left.items() if v > 0]
        if not kinds:
            break
        kind = rng.choice(kinds)
        name = _vending_name(rng) if kind == "vending" else swapped(kind) if kind in SWAP else kind
        if _try(ctx, name, wall, u) is not None:
            left[kind] -= 1
