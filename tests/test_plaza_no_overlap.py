import pytest

from tests.plaza_world import body_points, inside_box, props, z_overlap
from tests.street_world import World, load_world, needs_real
from your_package.bl.osm_plan_arch import ARCH

pytestmark = needs_real


@pytest.fixture(scope="module")
def world() -> World:
    return load_world()


def test_props_stay_off_roadway_and_buildings(world: World) -> None:
    items = [a for a in props(world) if a.name != ARCH]
    assert len(items) > 80
    for a in items:
        for p in body_points(a):
            assert not world.roadway(p), (a.name, round(a.x), round(a.y))
            assert not world.in_building(p), (a.name, round(a.x), round(a.y))


def test_props_do_not_overlap_other_placed_things(world: World) -> None:
    mine = props(world)
    assert len(mine) > 80
    for a in mine:
        for o in world.plan.attachments:
            if o is a or not z_overlap(a, o):
                continue
            assert not inside_box(a, (o.x, o.y)), (a.name, o.name, round(a.x), round(a.y))
            if o in mine and o.name != ARCH:
                assert not any(inside_box(a, p) for p in body_points(o)), (a.name, o.name)
