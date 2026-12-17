from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_types import Point

SINK_M = 0.3


def foot(ground: Ground, p: Point) -> float:
    """Where a structure's underside starts: just below the ground, 0 on a flat world."""
    return 0 if ground.flat else ground(*p) - SINK_M


def low_foot(ground: Ground, *pts: Point) -> float:
    return min(foot(ground, p) for p in pts)


def high_ground(ground: Ground, *pts: Point) -> float:
    return 0.0 if ground.flat else max(ground(*p) for p in pts)
