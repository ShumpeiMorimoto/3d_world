from math import hypot
from statistics import median

from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_types import Point, Role

SAMPLE_STEP_M = 2.0
SKIRT_DEPTH_M = 0.3
SKIRT_MIN_GAP_M = 0.02


def _edge_samples(a: Point, b: Point, ground: Ground) -> list[float]:
    n = max(1, int(hypot(b[0] - a[0], b[1] - a[1]) / SAMPLE_STEP_M))
    return [
        ground(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)
    ]


def building_base(
    outline: tuple[Point, ...], roles: tuple[Role, ...], ground: Ground
) -> tuple[float, float, tuple[int, ...]]:
    if ground.flat:
        return 0.0, 0.0, ()
    n = len(outline)
    per_edge = [_edge_samples(outline[i], outline[(i + 1) % n], ground) for i in range(n)]
    street = [v for i in range(n) if roles[i] == "street" for v in per_edge[i]]
    floor = float(median(street or [v for vs in per_edge for v in vs]))
    low = min(min(vs) for vs in per_edge)
    skirts = tuple(i for i in range(n) if min(per_edge[i]) < floor - SKIRT_MIN_GAP_M)
    return floor, low - SKIRT_DEPTH_M, skirts
