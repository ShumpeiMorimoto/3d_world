import pytest

from tests.plaza_world import body_points
from tests.street_world import World, front, load_world, needs_real
from your_package.bl.osm_plan_fine import swapped

pytestmark = needs_real
VENDING = (swapped("vending_a"), swapped("vending_b"))
BOX = swapped("utility_box")


@pytest.fixture(scope="module")
def world() -> World:
    return load_world()


def test_each_sidewalk_prop_kind_is_modest(world: World) -> None:
    assert 10 <= len(world.of(*VENDING)) <= 25
    assert 10 <= len(world.of(BOX)) <= 25
    assert 10 <= len(world.of(swapped("bike_rack"))) <= 25


def test_vending_machines_stand_with_their_back_to_a_wall(world: World) -> None:
    items = world.of(*VENDING, BOX)
    assert items
    for a in items:
        f = front(a)
        behind = (a.x - f[0] * 0.6, a.y - f[1] * 0.6)
        assert world.in_building(behind), (a.name, round(a.x), round(a.y))
        assert all(not world.in_building(p) for p in body_points(a)), (a.name,)
