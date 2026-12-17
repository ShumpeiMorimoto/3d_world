import random
from collections.abc import Iterator
from dataclasses import dataclass

from your_package.bl.osm_plan_lanes import (
    NEAR_M,
    StreetCtx,
    is_arterial,
    left_of,
    point_at,
    polyline_len,
)
from your_package.bl.osm_plan_types import Point, RoadPlan


@dataclass(frozen=True, slots=True)
class EdgeSpot:
    """A point beside an arterial: tangent along the road, normal pointing away from it."""

    road: RoadPlan
    s: float
    point: Point
    tangent: Point
    normal: Point
    side: int


def arterial_edges(
    ctx: StreetCtx,
    rng: random.Random,
    step: tuple[float, float],
    setback: float,
    reach: float = NEAR_M,
) -> Iterator[EdgeSpot]:
    """Both sides of every arterial within `reach` of the origin, one spot per random step."""
    for r in ctx.roads:
        if not is_arterial(r):
            continue
        total = polyline_len(r.points)
        for side in (1, -1):
            s = rng.uniform(0.0, step[1])
            while s < total:
                c, t = point_at(r.points, s)
                nx, ny = left_of(t)
                n = (nx * side, ny * side)
                p = (c[0] + n[0] * (r.width / 2 + setback), c[1] + n[1] * (r.width / 2 + setback))
                if ctx.near_origin(p, reach):
                    yield EdgeSpot(r, s, p, t, n, side)
                s += rng.uniform(*step)
