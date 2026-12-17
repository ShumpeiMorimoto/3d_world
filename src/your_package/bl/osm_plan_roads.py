from math import hypot

from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_types import Point, RoadKind, RoadPlan
from your_package.osm.types import Road

CAR = frozenset(
    {
        "motorway",
        "trunk",
        "primary",
        "secondary",
        "tertiary",
        "unclassified",
        "residential",
        "service",
        "motorway_link",
        "trunk_link",
        "primary_link",
        "secondary_link",
        "tertiary_link",
    }
)
WALK = frozenset({"pedestrian", "footway"})
SAMPLE_STEP_M = 1.5
MIN_RUN_M = 1.5


def road_kind(highway: str) -> RoadKind | None:
    if highway in CAR:
        return "car"
    if highway in WALK:
        return "walk"
    return None


def split_roads(roads: tuple[Road, ...]) -> tuple[list[Road], list[Road]]:
    """(drawn on the ground, elevated: bridge or layer > 0); tunnels and layer < 0 are dropped."""
    ground: list[Road] = []
    elevated: list[Road] = []
    for r in roads:
        if road_kind(r.highway) is None or r.tunnel or r.layer < 0:
            continue
        (elevated if r.bridge or r.layer > 0 else ground).append(r)
    return ground, elevated


def _samples(pts: tuple[Point, ...]) -> list[tuple[Point, bool]]:
    out: list[tuple[Point, bool]] = [(pts[0], True)]
    for a, b in zip(pts, pts[1:], strict=False):
        n = max(1, int(hypot(b[0] - a[0], b[1] - a[1]) / SAMPLE_STEP_M))
        for k in range(1, n):
            t = k / n
            out.append(((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), False))
        out.append((b, True))
    return out


def clip_outside(pts: tuple[Point, ...], inside: PolygonIndex) -> list[tuple[Point, ...]]:
    """Runs of the polyline that are not inside any building."""
    samples = _samples(pts)
    flags = [inside.containing(p) is not None for p, _ in samples]
    if not any(flags):
        return [pts]
    runs: list[tuple[Point, ...]] = []
    cur: list[tuple[Point, bool]] = []
    for s, f in zip(samples, flags, strict=True):
        if f:
            if cur:
                runs.append(_thin(cur))
            cur = []
        else:
            cur.append(s)
    if cur:
        runs.append(_thin(cur))
    return [r for r in runs if len(r) >= 2 and _length(r) >= MIN_RUN_M]


def _thin(run: list[tuple[Point, bool]]) -> tuple[Point, ...]:
    keep = [p for i, (p, v) in enumerate(run) if v or i in (0, len(run) - 1)]
    return tuple(keep)


def _length(pts: tuple[Point, ...]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:], strict=False))


def plan_roads(roads: list[Road], inside: PolygonIndex) -> list[RoadPlan]:
    out: list[RoadPlan] = []
    for r in roads:
        kind = road_kind(r.highway)
        if kind is None:
            continue
        width = max(r.width_m, 2.0)
        for run in clip_outside(r.points, inside):
            out.append(RoadPlan(r.osm_id, run, width, kind, r.highway))
    return out


def plan_elevated(roads: list[Road]) -> list[RoadPlan]:
    out: list[RoadPlan] = []
    for r in roads:
        kind = road_kind(r.highway)
        if kind is not None:
            out.append(RoadPlan(r.osm_id, r.points, max(r.width_m, 2.0), kind, r.highway))
    return out
