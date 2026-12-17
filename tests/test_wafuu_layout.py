from your_package.bl import wafuu_terrain
from your_package.bl.footprint import distance, overlaps
from your_package.bl.wafuu_plan import plan_wafuu_town
from your_package.bl.wafuu_types import BUILDINGS, SIZES

PLAN = plan_wafuu_town()


def test_buildings_do_not_overlap_each_other():
    b = PLAN.buildings
    for i, a in enumerate(b):
        assert not any(overlaps(a.box, c.box) for c in b[i + 1 :]), a


def test_buildings_stay_off_street_river_and_shrine_path():
    for b in PLAN.buildings:
        assert not any(overlaps(b.box, z) for z in PLAN.path_zones), b


def test_same_house_is_never_next_to_itself_along_a_street_side():
    for north in (True, False):
        row = sorted(
            (
                i
                for i in PLAN.items
                if i.name in BUILDINGS and (i.y > 0) == north and i.rot_deg in (0.0, 180.0)
            ),
            key=lambda i: i.x,
        )
        for a, b in zip(row, row[1:], strict=False):
            assert a.name != b.name, (a, b)


def test_trees_stay_out_of_buildings_and_river():
    for t in PLAN.items:
        if t.name in ("matsu", "sakura"):
            assert not wafuu_terrain.in_river(t.x, t.y), t
            assert all(distance(t.x, t.y, b.box) > 0.5 for b in PLAN.buildings), t


def test_people_do_not_stand_inside_buildings_or_water():
    for p in PLAN.people:
        assert all(distance(p.x, p.y, b.box) > 0.3 for b in PLAN.buildings), p
        assert p.z_off > 0 or not wafuu_terrain.in_river(p.x, p.y), p
    assert 12 <= len(PLAN.people) <= 16


def test_size_table_has_every_placed_item():
    assert all(i.name in SIZES for i in PLAN.items)
