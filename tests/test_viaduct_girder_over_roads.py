from math import hypot

from tests.viaduct_world import deck_polygon, needs_real, world
from your_package.bl.osm_plan_geom import point_in_polygon

pytestmark = needs_real


def _samples(pts, step=1.0):
    for a, b in zip(pts, pts[1:], strict=False):
        n = max(1, int(hypot(b[0] - a[0], b[1] - a[1]) / step))
        for k in range(n + 1):
            yield a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n


def test_car_roads_under_the_rail_viaduct_run_beneath_a_girder_span() -> None:
    _, plan = world()
    walls = [deck_polygon(v) for v in plan.viaducts if v.kind == "jr_wall"]
    girders = [deck_polygon(v) for v in plan.viaducts if v.kind == "jr_girder"]
    assert girders
    under = 0
    for r in plan.roads:
        if r.kind != "car":
            continue
        for p in _samples(r.points):
            assert not any(point_in_polygon(p, w) for w in walls), (r.osm_id, p)
            under += any(point_in_polygon(p, g) for g in girders)
    assert under > 10
