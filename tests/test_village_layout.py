import math

from your_package.bl.footprint import Box, distance, overlaps
from your_package.bl.village_plan import PLAZA_HALF, plan_village
from your_package.bl.village_scatter import Blocker, scatter_village

SEEDS = (5, 6, 7)


def test_houses_do_not_overlap_each_other():
    for seed in SEEDS:
        houses = plan_village(seed).houses
        for i, a in enumerate(houses):
            for b in houses[i + 1 :]:
                assert not overlaps(a.box, b.box), (seed, a.box, b.box)


def test_houses_keep_off_roads_and_plaza():
    plaza = Box(0.0, 0.0, 0.0, 2 * PLAZA_HALF, 2 * PLAZA_HALF)
    for seed in SEEDS:
        plan = plan_village(seed)
        for h in plan.houses:
            assert not any(overlaps(h.box, r) for r in plan.roads + [plaza])


def test_same_house_type_is_never_adjacent_in_a_row():
    for seed in SEEDS:
        rows: dict[int, list] = {}
        for h in plan_village(seed).houses:
            rows.setdefault(h.row, []).append(h)
        for row in rows.values():
            for a, b in zip(row, row[1:], strict=False):
                assert a.type != b.type


def test_people_stand_clear_of_buildings_and_fixtures():
    for seed in SEEDS:
        plan = plan_village(seed)
        assert plan.people
        for p in plan.people:
            assert all(distance(p.x, p.y, b) > 0.4 for b in plan.solids), (seed, p)


def test_scatter_stays_off_roads_and_solids():
    plan = plan_village(5)
    blocker = Blocker(plan)
    items = [i for i in scatter_village(5, plan) if "crops" not in i.kind]
    assert items
    assert not any(blocker.blocked(i.x, i.y, 0.0) for i in items)
    assert all(math.isfinite(i.x + i.y) for i in items)
