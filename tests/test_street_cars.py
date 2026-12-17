from math import hypot

import pytest

from tests.street_world import World, body_points, front, load_world, needs_real
from your_package.bl.osm_plan_fine import SEDANS, fine_ref
from your_package.bl.osm_plan_geom import dist_point_segment, in_crossing
from your_package.bl.osm_plan_street_stats import CAR_NAMES, kind_counts

pytestmark = needs_real


@pytest.fixture(scope="module")
def world() -> World:
    return load_world()


def _cars(w: World):
    return w.of(*CAR_NAMES)


def test_car_mix_follows_the_target_shares(world: World) -> None:
    counts = kind_counts(_cars(world))
    total = sum(counts.values())
    assert 150 <= total <= 170
    sedans = sum(counts[fine_ref(n)] for n in SEDANS)
    shares = {
        "taxi": counts[fine_ref("taxi")] / total,
        "sedan": sedans / total,
        "van": counts[fine_ref("van")] / total,
        "kei": counts[fine_ref("kei_car")] / total,
        "truck": counts[fine_ref("truck_small")] / total,
        "bus": counts[fine_ref("bus")] / total,
    }
    target = {"taxi": 0.30, "sedan": 0.30, "van": 0.15, "kei": 0.12, "truck": 0.08, "bus": 0.05}
    for k, v in target.items():
        assert abs(shares[k] - v) <= 0.03, (k, shares[k])
    each = [counts[fine_ref(n)] for n in SEDANS]
    assert max(each) - min(each) <= 2


def test_cars_sit_on_the_roadway_and_not_in_buildings(world: World) -> None:
    bad = [
        a
        for a in _cars(world)
        if not all(world.roadway(p) and not world.in_building(p) for p in body_points(a))
    ]
    assert not bad, [(a.name, round(a.x), round(a.y)) for a in bad[:5]]


def test_cars_keep_left_on_two_way_roads(world: World) -> None:
    oneway = {r.osm_id: r.oneway for r in world.data.roads}
    checked = 0
    for a in _cars(world):
        near = world.cars.nearest((a.x, a.y))
        assert near is not None
        p, q, _, owner = near
        if oneway.get(owner, False):
            continue
        dx, dy = q[0] - p[0], q[1] - p[1]
        h = front(a)
        assert abs(dx * h[0] + dy * h[1]) / hypot(dx, dy) > 0.7, (a.name, a.x, a.y)
        side = (a.x - p[0]) * dy - (a.y - p[1]) * dx
        if dx * h[0] + dy * h[1] < 0:
            side = -side
        assert side < 0.0, (a.name, round(a.x), round(a.y))
        checked += 1
    assert checked > 50


def test_cars_stay_off_crossings_and_stop_lines(world: World) -> None:
    stops = [ln for ln in world.plan.lines if ln.width == 0.5]
    assert stops
    for a in _cars(world):
        for p in body_points(a):
            assert not any(in_crossing(p[0], p[1], c, 0.0) for c in world.plan.crossings), a
            for ln in stops:
                d = dist_point_segment(p, (ln.x0, ln.y0), (ln.x1, ln.y1))
                assert d > ln.width / 2, (a.name, round(a.x), round(a.y))


def test_cars_do_not_overlap_each_other(world: World) -> None:
    cars = _cars(world)
    for i, a in enumerate(cars):
        for b in cars[i + 1 :]:
            if hypot(a.x - b.x, a.y - b.y) < 2.5:
                pytest.fail(f"{a.name} and {b.name} overlap near {round(a.x)},{round(a.y)}")
