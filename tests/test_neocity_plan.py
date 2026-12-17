from collections import defaultdict

from your_package.bl import neocity_layout as lay
from your_package.bl.footprint import Box, corners, distance, overlaps
from your_package.bl.neocity_plan import plan_neocity
from your_package.bl.neocity_types import BUILDINGS, CARS, Item

PLAN = plan_neocity()
GROUND = {"track_span", "skywalk", "gate_arch", "billboard", "fountain", "plaza_steps"}


def test_buildings_stay_off_roads_walks_and_plaza():
    for b in PLAN.buildings:
        assert not any(overlaps(b.box, r) for r in lay.reserved()), b


def test_buildings_do_not_overlap_each_other():
    bs = PLAN.buildings
    for i, a in enumerate(bs):
        assert not any(overlaps(a.box, c.box) for c in bs[i + 1 :]), a


def test_buildings_stay_off_track_and_structures():
    solid = [i for i in PLAN.items if i.name in GROUND and i.name != "track_span"]
    track = Box((lay.X_W + lay.X_E) / 2, 0.0, 0.0, lay.X_E - lay.X_W, 4.4)
    for b in PLAN.buildings:
        if b.name in ("station", "tower_podium") and b.row == "end":
            continue
        assert not overlaps(b.box, track), b
        assert not any(overlaps(b.box, s.box) for s in solid), b


def test_same_building_is_never_next_to_itself_along_a_row():
    rows: dict[str, list[Item]] = defaultdict(list)
    for b in PLAN.buildings:
        rows[b.row].append(b)
    for items in rows.values():
        key = (lambda i: i.x) if items[0].rot_deg in (0.0, 180.0) else (lambda i: i.y)
        items.sort(key=key)
        assert all(a.name != b.name for a, b in zip(items, items[1:], strict=False))


def test_people_stand_on_walks_or_plaza_not_in_buildings_or_roads():
    solid = [i for i in PLAN.items if i.name in BUILDINGS or i.name in GROUND]
    assert 14 <= len(PLAN.people) <= 18
    for p in PLAN.people:
        assert lay.zone(p.x, p.y) in ("walk", "plaza"), p
        assert not any(distance(p.x, p.y, s.box) < 0.0 for s in solid if s.name != "bench"), p


def test_people_keep_to_the_frontage_so_sight_lines_stay_open():
    for p in PLAN.people:
        if p.action == "sit" or lay.zone(p.x, p.y) != "walk":
            continue
        near = min(distance(p.x, p.y, b.box) for b in PLAN.buildings)
        assert near < 2.5, p


def test_cars_stay_in_lanes_and_never_overlap():
    cars = [i for i in PLAN.items if i.name in CARS]
    roads = [lay.to_box(r) for r in lay.ROADS]
    for c in cars:
        assert all(lay.zone(x, y) == "road" for x, y in corners(c.box)), c
    for i, a in enumerate(cars):
        assert not any(overlaps(a.box, b.box) for b in cars[i + 1 :]), a
    assert roads
