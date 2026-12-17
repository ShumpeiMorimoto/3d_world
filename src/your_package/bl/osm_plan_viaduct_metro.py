from math import hypot

from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_types import Attach, Point, Viaduct
from your_package.bl.osm_plan_viaduct_bundle import (
    Bundle,
    clipped_track,
    kept_intervals,
    layout,
    make_bundle,
)
from your_package.bl.osm_plan_viaduct_clearance import live_intervals, split_piece
from your_package.bl.osm_plan_viaduct_line import arc_length, chain_ways
from your_package.bl.osm_plan_viaduct_trains import place_train, train_length
from your_package.osm.types import OsmData

LINE_NAME = "銀座線"
Z_METRO = 12.0
STEP_M = 12.0
SPLIT_M = 96.0
CARS = 6
METRO_MARGIN_M = 2.2
DECK_THICK_M = 1.2


def plan_metro(
    data: OsmData, polys: PolygonIndex, ground: Ground = FLAT
) -> tuple[list[Viaduct], list[Attach]]:
    ways = [
        r.points
        for r in data.rails
        if r.railway == "subway" and r.bridge and r.layer > 0 and LINE_NAME in (r.name or "")
    ]
    chains = chain_ways(ways)
    chains.sort(key=lambda c: -arc_length(c))
    groups: list[list[tuple[Point, ...]]] = []
    for c in chains:
        near = next((g for g in groups if _parallel(g[0], c)), None)
        (near.append(c) if near is not None else groups.append([c]))
    via: list[Viaduct] = []
    best: tuple[float, Bundle, tuple[float, float]] | None = None
    for g in groups:
        b = make_bundle(g, METRO_MARGIN_M, 0.3)
        if b is None:
            continue
        kept = kept_intervals(b, polys)
        spans: list[tuple[float, float]] = []
        for _kind, lo, hi, caps in layout(kept, [], SPLIT_M):
            vs, sp = split_piece(b, "metro", lo, hi, Z_METRO, DECK_THICK_M, STEP_M, caps, ground)
            via += vs
            spans += sp
        for k in kept if ground.flat else live_intervals(spans):
            if best is None or k[1] - k[0] > best[0]:
                best = (k[1] - k[0], b, k)
    return via, _train(best)


def _parallel(a: tuple[Point, ...], c: tuple[Point, ...]) -> bool:
    ax, ay = a[-1][0] - a[0][0], a[-1][1] - a[0][1]
    cx, cy = c[-1][0] - c[0][0], c[-1][1] - c[0][1]
    la, lc = hypot(ax, ay), hypot(cx, cy)
    if abs(ax * cx + ay * cy) / (la * lc) < 0.97:
        return False
    mx, my = (c[0][0] + c[-1][0]) / 2, (c[0][1] + c[-1][1]) / 2
    t = sorted(((p[0] - a[0][0]) * ax + (p[1] - a[0][1]) * ay) / la for p in (c[0], c[-1]))
    overlap = min(t[1], la) - max(t[0], 0.0)
    return overlap > 30.0 and abs((mx - a[0][0]) * ay - (my - a[0][1]) * ax) / la < 40.0


def _train(best: tuple[float, Bundle, tuple[float, float]] | None) -> list[Attach]:
    if best is None:
        return []
    names = [swapped("train_yellow")] * CARS
    need = train_length(names) + 2.0
    _, b, (lo, hi) = best
    if hi - lo < need:
        return []
    idx = 0
    sub = tuple(b.world(*p) for p in clipped_track(b.tracks[idx], lo, hi))
    return place_train(sub, arc_length(sub) / 2, names, True, Z_METRO)
