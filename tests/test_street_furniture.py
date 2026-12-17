import pytest

from tests.street_world import World, load_world, needs_real
from your_package.bl.osm_plan_fine import TREES, fine_ref, swapped
from your_package.bl.osm_plan_geom import in_crossing
from your_package.bl.osm_plan_street_stats import RAIL_MAX, TREE_TOTAL, kind_counts

pytestmark = needs_real
LAMP = fine_ref("lamp_post")
RAIL = swapped("guard_rail")
SIGNAL = swapped("signal_car")
TREE_NAMES = tuple(fine_ref(n) for n in TREES)


@pytest.fixture(scope="module")
def world() -> World:
    return load_world()


def test_lamps_trees_and_rails_stay_off_the_roadway_and_buildings(world: World) -> None:
    items = world.of(LAMP, *TREE_NAMES, RAIL)
    assert items
    for a in items:
        assert not world.roadway((a.x, a.y)), (a.name, round(a.x), round(a.y))
        assert not world.in_building((a.x, a.y)), (a.name, round(a.x), round(a.y))


def test_rails_leave_crossings_open(world: World) -> None:
    rails = world.of(RAIL)
    assert len(rails) >= 50
    for a in rails:
        assert not any(in_crossing(a.x, a.y, c, 0.0) for c in world.plan.crossings)


def test_osm_lamps_and_trees_are_used_and_trees_are_added(world: World) -> None:
    osm_trees = [p for p in world.data.pois if p.kind == "tree"]
    placed = world.of(*TREE_NAMES)
    kept = [
        p
        for p in osm_trees
        if any(abs(a.x - p.point[0]) < 1e-6 and abs(a.y - p.point[1]) < 1e-6 for a in placed)
    ]
    assert len(kept) >= 0.5 * len(osm_trees)
    assert len(placed) >= 30
    lamps = world.of(LAMP)
    assert len(lamps) >= 20
    for p in (p for p in world.data.pois if p.kind == "street_lamp"):
        if not world.roadway(p.point):
            assert any(abs(a.x - p.point[0]) < 1e-6 and abs(a.y - p.point[1]) < 1e-6 for a in lamps)


def test_street_object_counts_are_capped_and_counted(world: World) -> None:
    street = [a for a in world.plan.attachments if a.name in kind_counts(world.plan.attachments)]
    counts = kind_counts(street)
    assert counts[SIGNAL] > 0 and counts[RAIL] > 0
    assert counts[RAIL] <= RAIL_MAX
    assert sum(counts[n] for n in TREE_NAMES) <= TREE_TOTAL


def test_plan_is_deterministic(world: World) -> None:
    again = load_world()
    assert again.plan.attachments == world.plan.attachments
