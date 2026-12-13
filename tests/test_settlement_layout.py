import math
import random

from your_package.bl.footprint import Box, distance, overlaps
from your_package.bl.settlement_layout import (
    BuildingSpec,
    Plan,
    PropField,
    PropSpec,
    facade_clutter,
    layout_buildings,
)

POOL = [
    BuildingSpec("a", 5.5, 5.3, 90.0),
    BuildingSpec("b", 9.6, 14.0, -90.0),
    BuildingSpec("c", 9.0, 10.0, 90.0),
    BuildingSpec("d", 5.7, 10.0, 90.0),
]
PLAN = Plan()


def _layout(seed: int):
    return layout_buildings(random.Random(seed), POOL, PLAN)


def test_boxes_overlap_detects_rotated_contact():
    a = Box(0, 0, 0, 4, 4)
    assert overlaps(a, Box(3.5, 0, 45, 4, 4))
    assert not overlaps(a, Box(6.0, 0, 45, 4, 4))
    assert distance(5.0, 0.0, a) == 3.0


def test_layout_has_many_buildings_without_overlap():
    for seed in range(5):
        placed = _layout(seed)
        assert len(placed) >= 10
        for i, p in enumerate(placed):
            for q in placed[i + 1 :]:
                assert not overlaps(p.box, q.box, 0.5)


def test_street_and_plaza_stay_open():
    street = Box(0, 0, 0, 2 * PLAN.street_len, 2 * PLAN.street_half)
    plaza = Box(0, 0, 0, 2 * (PLAN.plaza_half - 1.5), 2 * (PLAN.plaza_half - 1.5))
    for p in _layout(1):
        assert not overlaps(p.box, street)
        assert not overlaps(p.box, plaza)


def test_fronts_face_the_open_space():
    for p in _layout(2):
        fx, fy = math.cos(math.radians(p.face_deg)), math.sin(math.radians(p.face_deg))
        assert fy * p.box.y < 0
        assert abs(fx) < 1e-9


def test_facade_clutter_stays_clear_of_buildings():
    placed = _layout(3)
    field = PropField(placed)
    rng = random.Random(3)
    facade_clutter(rng, field, placed, [PropSpec("crate", 0.5)], (2, 3))
    assert field.items
    for item in field.items:
        assert all(distance(item.x, item.y, p.box) >= item.radius for p in placed)
