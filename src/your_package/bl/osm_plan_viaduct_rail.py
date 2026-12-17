from math import hypot

from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_types import Attach, Point, RoadPlan, Viaduct
from your_package.bl.osm_plan_viaduct_bundle import (
    Bundle,
    clipped_track,
    girder_spans,
    kept_intervals,
    layout,
    make_bundle,
    piece,
)
from your_package.bl.osm_plan_viaduct_clearance import live_intervals, split_piece
from your_package.bl.osm_plan_viaduct_line import chain_ways, runs, slice_arc
from your_package.bl.osm_plan_viaduct_masts import plan_masts
from your_package.bl.osm_plan_viaduct_trains import green_set, place_train, train_length
from your_package.osm.types import OsmData

JR_NAMES = ("山手線", "山手貨物線")
Z_DECK = 7.0
WALL_STEP_M = 8.5
GIRDER_STEP_M = 12.0
SPLIT_M = 90.0
Y_RANGE = (-165.0, 345.0)
WALL_THICK_M = 1.4
TRAINS = ((10, True, 2), (8, False, 0))


def _inside(p: Point) -> bool:
    return Y_RANGE[0] <= p[1] <= Y_RANGE[1] and abs(p[0]) <= 345.0


def jr_chains(data: OsmData) -> list[tuple[Point, ...]]:
    ways = [
        r.points
        for r in data.rails
        if r.railway == "rail"
        and not r.tunnel
        and r.layer >= 0
        and any(n in (r.name or "") for n in JR_NAMES)
    ]
    out = []
    for c in chain_ways(ways):
        best = max(runs(c, _inside, 2.0), key=lambda r: r[1] - r[0], default=None)
        if best is not None and best[1] - best[0] > 50.0:
            out.append(slice_arc(c, *best))
    return out


def plan_jr(
    data: OsmData, roads: tuple[RoadPlan, ...], polys: PolygonIndex, ground: Ground = FLAT
) -> tuple[list[Viaduct], list[Attach]]:
    b = make_bundle(jr_chains(data))
    if b is None:
        return [], []
    kept = kept_intervals(b, polys)
    parts = layout(kept, girder_spans(b, roads), SPLIT_M)
    via: list[Viaduct] = []
    spans: list[tuple[float, float]] = []
    for kind, lo, hi, caps in parts:
        if kind == "girder":
            via.append(piece(b, "jr_girder", lo, hi, Z_DECK, GIRDER_STEP_M, caps))
            spans.append((lo, hi))
        else:
            vs, sp = split_piece(
                b, "jr_wall", lo, hi, Z_DECK, WALL_THICK_M, WALL_STEP_M, caps, ground
            )
            via += vs
            spans += sp
    live = kept if ground.flat else live_intervals(spans)
    objects = plan_masts(b, live, Z_DECK) + _trains(b, live, [p for p in parts if p[0] == "girder"])
    return via, objects


def _trains(
    b: Bundle,
    kept: list[tuple[float, float]],
    girders: list[tuple[str, float, float, tuple[bool, bool]]],
) -> list[Attach]:
    if not kept:
        return []

    def dist(g: tuple[str, float, float, tuple[bool, bool]]) -> float:
        p = b.world((g[1] + g[2]) / 2, b.centre_half((g[1] + g[2]) / 2)[0])
        return hypot(*p)

    anchor = min(girders, key=dist)[1:3] if girders else kept[0]
    anchor_s = (anchor[0] + anchor[1]) / 2
    order = sorted(range(len(b.tracks)), key=lambda i: b.lateral_of(i, b.s0))
    out: list[Attach] = []
    used: list[tuple[int, float, float]] = []
    for cars, forward, rank in TRAINS:
        names = green_set(cars)
        need = train_length(names) + 2.0
        idx = order[min(rank, len(order) - 1)]
        cand = [k for k in kept if k[1] - k[0] >= need]
        if not cand:
            continue
        if not used:
            lo, hi = next((k for k in cand if k[0] <= anchor_s <= k[1]), cand[0])
            centre_s = anchor_s
        else:
            lo, hi = max(cand, key=lambda k: (abs((k[0] + k[1]) / 2 - used[0][1]), k[1] - k[0]))
            centre_s = (lo + hi) / 2
        centre_s = max(lo + need / 2, min(hi - need / 2, centre_s))
        sub = tuple(b.world(*p) for p in clipped_track(b.tracks[idx], lo, hi))
        scale = _arc(sub) / (hi - lo)
        out += place_train(sub, (centre_s - lo) * scale, names, forward, Z_DECK)
        used.append((idx, centre_s, need))
    return out


def _arc(pts: tuple[Point, ...]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:], strict=False))
