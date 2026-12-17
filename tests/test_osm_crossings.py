import math

import pytest

from your_package.bl.osm_geo_roads import STRIPE_PITCH_M, STRIPE_W_M, crossing_stripes
from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_types import CrossingPlan
from your_package.osm.types import Crossing, OsmData, Road


def cw(oid: int, *pts: tuple[float, float]) -> Crossing:
    return Crossing(oid, "footway_crossing", tuple(pts))


def road(oid: int, pts, highway: str, width: float) -> Road:
    return Road(oid, tuple(pts), highway, width, False, False, 0, None, False, False)


def plan(crossings, roads=(), origin=(0.0, 0.0)):
    return plan_osm(OsmData(350.0, (), tuple(roads), (), tuple(crossings)), origin)


def test_stripes_lie_across_the_walking_direction() -> None:
    c = CrossingPlan(10.0, 5.0, 30.0, 12.0, 5.0, "way")
    walk = (math.cos(math.radians(30.0)), math.sin(math.radians(30.0)))
    stripes = crossing_stripes(c)
    for _cx, _cy, ux, uy, half_l, half_w in stripes:
        assert ux * walk[0] + uy * walk[1] == pytest.approx(0.0, abs=1e-9)
        assert half_l == pytest.approx(c.width / 2)
        assert half_w == pytest.approx(STRIPE_W_M / 2)
    along = [(s[0] - c.x) * walk[0] + (s[1] - c.y) * walk[1] for s in stripes]
    gaps = {round(b - a, 6) for a, b in zip(along, along[1:], strict=False)}
    assert gaps == {STRIPE_PITCH_M}
    assert len(stripes) == int((c.length + STRIPE_W_M) // STRIPE_PITCH_M)
    assert max(abs(v) for v in along) + STRIPE_W_M / 2 <= c.length / 2 + 1e-9


def test_width_by_distance_and_road_class() -> None:
    roads = [
        road(1, [(-300, 100), (300, 100)], "primary", 10.0),
        road(2, [(-300, 200), (300, 200)], "residential", 6.0),
    ]
    cs = [
        cw(1, (0, -10), (0, 10)),
        cw(2, (100, 90), (100, 110)),
        cw(3, (100, 190), (100, 210)),
    ]
    widths = {c.y: c.width for c in plan(cs, roads).crossings}
    assert widths == {0.0: 9.0, 100.0: 5.0, 200.0: 3.5}


def test_no_diagonal_is_invented_for_the_scramble() -> None:
    sides = (
        cw(1, (-12, 17), (12, 17)),
        cw(2, (-12, -17), (12, -17)),
        cw(3, (-20, -10), (-20, 10)),
        cw(4, (20, -10), (20, 10)),
    )
    got = plan(sides).crossings
    assert len(got) == 4
    assert all(c.source != "diag" for c in got)


def test_footways_are_not_drawn_but_pedestrian_streets_are() -> None:
    roads = [
        road(1, [(0, 0), (50, 0)], "footway", 3.0),
        road(2, [(0, 20), (50, 20)], "pedestrian", 6.0),
    ]
    got = plan_osm(OsmData(350.0, (), tuple(roads), (), ())).roads
    assert [r.highway for r in got] == ["pedestrian"]


def test_stop_lines_only_on_major_road_junctions() -> None:
    roads = [
        road(1, [(-100, 0), (100, 0)], "primary", 12.0),
        road(2, [(0, -100), (0, 100)], "primary", 12.0),
        road(3, [(60, 0), (60, 300)], "residential", 6.0),
    ]
    cs = [cw(1, (10, -8), (10, 8)), cw(2, (60, 100), (60, 120))]
    got = plan_osm(OsmData(350.0, (), tuple(roads), (), tuple(cs)), (500.0, 500.0))
    stops = [d for d in got.lines if abs(d.width - 0.5) < 1e-9]
    assert len(stops) == 2
    assert all(abs(d.x0) < 30 and abs(d.y0) < 30 for d in stops)
