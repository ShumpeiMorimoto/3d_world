from functools import cache
from math import cos, hypot, radians, sin
from pathlib import Path

import pytest

from your_package.bl.osm_geo_viaduct_ribbon import edge, normals
from your_package.bl.osm_load import load_osm
from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import fine_stem
from your_package.bl.osm_plan_geom import dist_point_segment, point_in_polygon
from your_package.bl.osm_plan_mounts import footprint
from your_package.bl.osm_plan_types import Attach, OsmPlan, Point, Viaduct
from your_package.osm.types import OsmData

REAL = Path(__file__).resolve().parents[1] / ".cache" / "osm" / "shibuya.json"
needs_real = pytest.mark.skipif(not REAL.exists(), reason="no .cache/osm/shibuya.json")
STATION_ID = 904652357


@cache
def world() -> tuple[OsmData, OsmPlan]:
    data = load_osm("shibuya")
    return data, plan_osm(data)


def trains(plan: OsmPlan) -> list[Attach]:
    return [a for a in plan.attachments if fine_stem(a.name).startswith("train_")]


def edges(v: Viaduct) -> tuple[list[Point], list[Point]]:
    nrm = normals(v.points)
    hs = list(v.halves or (v.width / 2,) * len(v.points))
    return edge(v.points, nrm, hs), edge(v.points, nrm, [-h for h in hs])


def deck_polygon(v: Viaduct) -> tuple[Point, ...]:
    left, right = edges(v)
    return tuple(left + right[::-1])


def car_polygon(a: Attach) -> list[Point]:
    r = radians(a.rot_deg)
    w, d, _ = DIMS[a.name]
    return footprint(a.x, a.y, (sin(r), -cos(r)), w, d)


def dist_to_tracks(p: Point, plan: OsmPlan) -> float:
    best = 1e9
    for v in plan.viaducts:
        for t in v.tracks:
            for a, b in zip(t, t[1:], strict=False):
                best = min(best, dist_point_segment(p, a, b))
    return best


def in_any_building(p: Point, data: OsmData) -> bool:
    return any(point_in_polygon(p, b.outline) for b in data.buildings)


def overlap(a: list[Point], b: list[Point]) -> bool:
    for poly in (a, b):
        for i in range(len(poly)):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % len(poly)]
            nx, ny = y1 - y0, x0 - x1
            n = hypot(nx, ny)
            pa = [(px * nx + py * ny) / n for px, py in a]
            pb = [(px * nx + py * ny) / n for px, py in b]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return False
    return True
