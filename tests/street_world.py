from dataclasses import dataclass
from math import cos, radians, sin
from pathlib import Path

import pytest

from your_package.bl.osm_load import load_osm
from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_index import PolygonIndex, SegmentIndex
from your_package.bl.osm_plan_street_stats import TRIS
from your_package.bl.osm_plan_types import Attach, OsmPlan, Point
from your_package.osm.types import OsmData

REAL = Path(__file__).resolve().parents[1] / ".cache" / "osm" / "shibuya.json"
needs_real = pytest.mark.skipif(not REAL.exists(), reason="no .cache/osm/shibuya.json")


@dataclass(frozen=True)
class World:
    data: OsmData
    plan: OsmPlan
    cars: SegmentIndex
    polys: PolygonIndex

    def of(self, *names: str) -> list[Attach]:
        return [a for a in self.plan.attachments if a.name in names]

    def roadway(self, p: Point) -> bool:
        return self.cars.clearance(p) < 0.0

    def in_building(self, p: Point) -> bool:
        return self.polys.containing(p) is not None


def load_world() -> World:
    data = load_osm("shibuya")
    plan = plan_osm(data)
    cars = SegmentIndex()
    for r in plan.roads:
        if r.kind == "car":
            cars.add_polyline(r.points, r.width / 2, r.osm_id)
    polys = PolygonIndex([(b.osm_id, b.outline) for b in plan.buildings if b.drawn])
    return World(data, plan, cars, polys)


def front(a: Attach) -> Point:
    r = radians(a.rot_deg)
    return sin(r), -cos(r)


def arm(a: Attach) -> Point:
    r = radians(a.rot_deg)
    return cos(r), sin(r)


def body_points(a: Attach, step: float = 0.75) -> list[Point]:
    w, d, _ = DIMS[a.name]
    h = front(a)
    lx, ly = -h[1], h[0]
    n = int(d / step)
    return [
        (a.x + h[0] * (-d / 2 + d * i / n) + lx * lat, a.y + h[1] * (-d / 2 + d * i / n) + ly * lat)
        for i in range(n + 1)
        for lat in (-w / 2, 0.0, w / 2)
    ]


STREET_NAMES = frozenset(TRIS)
