import math
import random

from your_package.bl import (
    city_people,
    desert_people,
    frontage_layout,
    parked_cars,
    settlement_layout,
    street_furniture,
)
from your_package.bl.footprint import Box, distance
from your_package.bl.town_grid import on_road

SEED = 11


def _city():
    lots = frontage_layout.layout(SEED)
    props = street_furniture.plan_furniture(SEED, lots)
    cars = parked_cars.plan_cars(SEED)
    return lots, props, city_people.plan_city_people(SEED, lots, props, cars)


def test_city_people_stay_off_roads_and_buildings() -> None:
    lots, _, people = _city()
    assert 10 <= len(people) <= 24
    for p in people:
        assert not on_road(p.x, p.y, 0.3)
        assert all(distance(p.x, p.y, lot.box) > 0.5 for lot in lots)


def test_city_people_do_not_overlap() -> None:
    _, _, people = _city()
    for i, a in enumerate(people):
        for b in people[i + 1 :]:
            assert math.hypot(a.x - b.x, a.y - b.y) > 0.6


def test_desert_people_stay_out_of_buildings_and_stalls() -> None:
    rng = random.Random(7)
    plan = settlement_layout.Plan()
    pool = [settlement_layout.BuildingSpec(f"b{i}", 7.0 + i, 8.0, 90.0) for i in range(3)]
    placed = settlement_layout.layout_buildings(rng, pool, plan)
    stalls = ((-9.0, 10.0, -90.0), (9.0, 10.0, -90.0))
    boxes = [p.box for p in placed] + [Box(x, y, 0.0, 3.4, 3.0) for x, y, _ in stalls]
    people = desert_people.plan_desert_people(7, placed, boxes, [], plan, stalls, (2.0, 5.5))
    assert people
    for p in people:
        assert all(distance(p.x, p.y, b) > 0.5 for b in boxes)
