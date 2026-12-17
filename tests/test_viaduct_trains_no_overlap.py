from itertools import combinations

from tests.viaduct_world import car_polygon, needs_real, overlap, trains, world
from your_package.bl.osm_plan_fine import swapped

pytestmark = needs_real


def test_no_two_cars_overlap_in_plan() -> None:
    _, plan = world()
    cars = trains(plan)
    for a, b in combinations(cars, 2):
        assert not overlap(car_polygon(a), car_polygon(b)), (a, b)


def test_train_sets_have_the_requested_sizes() -> None:
    _, plan = world()
    names = [a.name for a in trains(plan)]
    assert names.count(swapped("train_yellow")) == 6
    assert names.count(swapped("train_green_cab")) == 4
    assert 12 <= names.count(swapped("train_green")) <= 18
