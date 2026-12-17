from math import cos, radians, sin

from tests.viaduct_world import dist_to_tracks, needs_real, trains, world
from your_package.bl.osm_plan_assets import DIMS

pytestmark = needs_real
MAX_OFF_M = 0.5


def test_every_car_sits_on_the_rail_polyline_at_centre_and_both_ends() -> None:
    _, plan = world()
    cars = trains(plan)
    assert len(cars) >= 24
    for a in cars:
        r = radians(a.rot_deg)
        fx, fy = sin(r), -cos(r)
        half = DIMS[a.name][1] / 2
        for k in (-1.0, 0.0, 1.0):
            p = (a.x + fx * half * k, a.y + fy * half * k)
            assert dist_to_tracks(p, plan) <= MAX_OFF_M, (a, k)


def test_cars_stand_on_the_rails_of_the_deck_they_run_on() -> None:
    _, plan = world()
    for a in trains(plan):
        assert a.z in (7.45, 12.45), a
