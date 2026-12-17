from math import hypot

import pytest

from tests.plaza_world import body_points
from tests.street_world import World, front, load_world, needs_real
from your_package.bl.osm_plan_fine import swapped

pytestmark = needs_real


@pytest.fixture(scope="module")
def world() -> World:
    return load_world()


def test_hachiko_statue_stands_at_its_osm_position(world: World) -> None:
    (statue,) = world.of("dog_statue")
    assert hypot(statue.x - 11.6, statue.y + 49.0) < 3.0


def test_statue_faces_the_crossing(world: World) -> None:
    (statue,) = world.of("dog_statue")
    f = front(statue)
    to_origin = (-statue.x, -statue.y)
    assert f[0] * to_origin[0] + f[1] * to_origin[1] > 0.9 * hypot(*to_origin)


def test_police_box_is_clear_of_roadway_and_buildings(world: World) -> None:
    (box,) = world.of(swapped("police_box"))
    for p in body_points(box):
        assert not world.roadway(p) and not world.in_building(p), (round(p[0]), round(p[1]))
    node = next(q.point for q in world.data.pois if q.kind == "police")
    assert hypot(box.x - node[0], box.y - node[1]) < 25.0


def test_subway_entrances_are_outside_buildings(world: World) -> None:
    entrances = world.of(swapped("subway_entrance"))
    assert len(entrances) >= 12
    for a in entrances:
        for p in body_points(a):
            assert not world.in_building(p), (round(a.x), round(a.y))


def test_subway_entrance_mouths_open_onto_free_ground(world: World) -> None:
    from your_package.bl.osm_plan_assets import DIMS

    d = DIMS[swapped("subway_entrance")][1]
    for a in world.of(swapped("subway_entrance")):
        fx, fy = front(a)
        for k in (0.8, 1.8, 2.8):
            p = (a.x + fx * (d / 2 + k), a.y + fy * (d / 2 + k))
            assert not world.roadway(p) and not world.in_building(p), (round(a.x), round(a.y), k)


def test_every_prop_near_the_origin_entrance_node_is_used(world: World) -> None:
    nodes = [
        q.point
        for q in world.data.pois
        if q.kind == "subway_entrance" and hypot(*q.point) < 60.0 and not world.in_building(q.point)
    ]
    entrances = world.of(swapped("subway_entrance"))
    for n in nodes:
        assert any(hypot(a.x - n[0], a.y - n[1]) < 10.0 for a in entrances), n
