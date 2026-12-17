from tests.viaduct_world import car_polygon, edges, in_any_building, needs_real, trains, world

pytestmark = needs_real


def test_cars_do_not_enter_any_building_outline() -> None:
    data, plan = world()
    for a in trains(plan):
        assert not any(in_any_building(p, data) for p in [*car_polygon(a), (a.x, a.y)]), a


def test_deck_edges_and_centre_stay_outside_every_building_outline() -> None:
    data, plan = world()
    assert len(plan.viaducts) > 20
    for v in plan.viaducts:
        left, right = edges(v)
        for p in [*left, *right, *v.points]:
            assert not in_any_building(p, data), (v.kind, p)
