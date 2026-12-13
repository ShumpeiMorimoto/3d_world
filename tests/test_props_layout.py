from collections import Counter

from your_package.bl.footprint import corners, overlaps
from your_package.bl.props_layout import (
    LANE_EAST,
    LANE_SOUTH,
    all_walls,
    building_rects,
    door_corridors,
    plan_props,
)
from your_package.bl.street_plan import plan_street

KEEP = [(-22.0, -12.8), (14.0, -13.6)]
PLAN = plan_props(11, KEEP)
GROUND = [i for i in PLAN.items if i.level == "ground"]


def test_every_kind_is_planned() -> None:
    kinds = Counter(i.kind for i in PLAN.items)
    for kind in ("tree", "lamp", "hydrant", "trash", "bench", "bollard", "car_sedan", "wall_lamp"):
        assert kinds[kind] > 0, kind
    assert 8 <= kinds["tree"] <= 24


def test_ground_items_stay_on_their_surface() -> None:
    street = plan_street()
    walks = street.paves
    for it in GROUND:
        if it.surface == "walk":
            assert any(all(r.contains(*p) for p in corners(it.box)) for r in walks), it


def test_ground_items_do_not_overlap() -> None:
    for i, a in enumerate(GROUND):
        for b in GROUND[i + 1 :]:
            assert not overlaps(a.box, b.box), (a, b)


def test_walkway_and_doors_stay_clear() -> None:
    corridors = door_corridors(all_walls())
    assert corridors
    for it in GROUND:
        if it.surface == "walk" and it.kind != "bollard":
            assert not overlaps(it.box, LANE_SOUTH), it
            assert not overlaps(it.box, LANE_EAST), it
        assert not any(overlaps(it.box, c) for c in corridors), it


def test_nothing_inside_buildings() -> None:
    for it in GROUND:
        for r in building_rects():
            assert not any(r.contains(*p) for p in corners(it.box)), it


def test_camera_positions_stay_free() -> None:
    for x, y in KEEP:
        for it in GROUND:
            assert not (abs(it.x - x) < 1.0 and abs(it.y - y) < 1.0), it


def test_cars_parallel_to_curb_with_gaps() -> None:
    cars = sorted(
        (i for i in GROUND if i.kind.startswith("car_") and -6 < i.y < -4), key=lambda i: i.x
    )
    for a, b in zip(cars, cars[1:], strict=False):
        gap = (b.x - a.x) - (a.box.d + b.box.d) / 2
        assert gap >= 0.9, (a, b)


def test_plan_is_deterministic() -> None:
    assert plan_props(11, KEEP) == PLAN


def test_attachments_sit_on_real_piers_and_bays() -> None:
    assert PLAN.spouts and PLAN.blades and PLAN.awnings
    for b in PLAN.blades:
        assert b.v0 >= 2.4
        assert b.u % 3.0 == 0.0
    for a in PLAN.awnings:
        assert 0 <= a.bay < 8
        assert 10.0 <= a.tilt_deg <= 30.0
    assert len({(a.building, a.face, a.bay) for a in PLAN.awnings}) == len(PLAN.awnings)


def test_wall_items_have_mount_heights() -> None:
    lamps = [i for i in PLAN.items if i.kind == "wall_lamp"]
    assert lamps
    assert all(2.0 <= i.z <= 3.0 for i in lamps)
    roof = [i for i in PLAN.items if i.level == "roof"]
    assert roof
    assert all(i.z >= 11.0 for i in roof)
