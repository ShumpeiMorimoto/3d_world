from math import hypot

import pytest

from tests.street_world import World, arm, load_world, needs_real
from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import swapped

pytestmark = needs_real
CAR = swapped("signal_car")
PED = swapped("signal_ped")


@pytest.fixture(scope="module")
def world() -> World:
    return load_world()


def test_every_near_signal_node_gets_car_signals(world: World) -> None:
    cars = world.of(CAR)
    nodes = [c.points[0] for c in world.data.crossings if c.kind == "traffic_signals"]
    near = [n for n in nodes if hypot(*n) <= 250.0 and world.cars.clearance(n) < 5.0]
    assert len(near) >= 15
    served = [n for n in near if any(hypot(a.x - n[0], a.y - n[1]) <= 40.0 for a in cars)]
    assert len(served) == len(near)


def test_signal_poles_stand_off_the_roadway_and_buildings(world: World) -> None:
    for a in world.of(CAR, PED):
        assert not world.roadway((a.x, a.y)), (a.name, round(a.x), round(a.y))
        assert not world.in_building((a.x, a.y)), (a.name, round(a.x), round(a.y))


def test_signal_arm_tips_reach_over_the_roadway(world: World) -> None:
    signals = world.of(CAR)
    assert len(signals) >= 40
    for a in signals:
        ax, ay = arm(a)
        reach = DIMS[CAR][0] - 0.6
        tip = (a.x + ax * reach, a.y + ay * reach)
        assert world.roadway(tip), (round(a.x), round(a.y))
        for k in (1.0, 2.0, 3.0):
            assert not world.in_building((a.x + ax * k, a.y + ay * k))


def test_pedestrian_signals_stand_at_both_ends_of_crossings(world: World) -> None:
    peds = world.of(PED)
    assert len(peds) >= 30
    for a in peds:
        d = min(hypot(a.x - c.x, a.y - c.y) - c.length / 2 for c in world.plan.crossings)
        assert d < 6.0, (round(a.x), round(a.y))
