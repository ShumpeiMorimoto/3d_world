from collections.abc import Callable
from math import hypot

from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_deck_profile import deck_profile, footbridge_z
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_types import Point, Viaduct
from your_package.bl.osm_plan_viaduct_line import arc_length, resample, runs, slice_arc
from your_package.osm.types import OsmData

AREA_M = 340.0
SPLIT_M = 90.0
STEP_M = 12.0
MOTORWAY_W = 10.0
Z_MOTORWAY = 13.0
Z_FOOT = 5.5
FOOT_MIN_LEN_M = 30.0
FOOT_REACH_M = 250.0
FOOT_MAX_W = 10.0
MIN_RUN_M = 12.0


def _pieces(
    pts: tuple[Point, ...],
    kind: str,
    width: float,
    z: float,
    polys: PolygonIndex,
    deck: Callable[[float], float] | None = None,
) -> list[Viaduct]:
    half = width / 2 + 0.5

    def free(p: Point) -> bool:
        if abs(p[0]) > AREA_M or abs(p[1]) > AREA_M:
            return False
        probes = [
            p,
            (p[0] + half, p[1]),
            (p[0] - half, p[1]),
            (p[0], p[1] + half),
            (p[0], p[1] - half),
        ]
        return all(polys.containing(q) is None for q in probes)

    out: list[Viaduct] = []
    for lo, hi in runs(pts, free, 1.0):
        if hi - lo < MIN_RUN_M:
            continue
        n = max(1, round((hi - lo) / SPLIT_M + 0.49))
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            sub = resample(slice_arc(pts, a, c), STEP_M)
            m = len(sub) - 1
            zs = tuple(deck(a + (c - a) * j / m) for j in range(m + 1)) if deck else ()
            out.append(
                Viaduct(
                    kind,
                    sub,
                    width,
                    max(zs) if zs else z,
                    halves=(width / 2,) * len(sub),
                    caps=(k == 0, k == n - 1),
                    zs=zs,
                )
            )
    return out


def plan_motorways(data: OsmData, polys: PolygonIndex, ground: Ground = FLAT) -> list[Viaduct]:
    out: list[Viaduct] = []
    for r in data.roads:
        if r.highway == "motorway" and r.bridge and not r.tunnel:
            deck = None if ground.flat else deck_profile(r.points, ground, Z_MOTORWAY)
            out += _pieces(r.points, "motorway", MOTORWAY_W, Z_MOTORWAY, polys, deck)
    return out


def plan_footbridges(data: OsmData, polys: PolygonIndex, ground: Ground = FLAT) -> list[Viaduct]:
    out: list[Viaduct] = []
    for r in data.roads:
        if r.highway != "footway" or not r.bridge or arc_length(r.points) < FOOT_MIN_LEN_M:
            continue
        if min(hypot(*p) for p in r.points) > FOOT_REACH_M:
            continue
        z = Z_FOOT if ground.flat else footbridge_z(r.points, ground, Z_FOOT)
        out += _pieces(r.points, "footbridge", max(3.0, min(r.width_m, FOOT_MAX_W)), z, polys)
    return out
