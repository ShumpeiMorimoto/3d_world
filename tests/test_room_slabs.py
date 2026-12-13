import pytest

from your_package.bl.facade_room_slabs import PARTS, WALL_T, slab_boxes

U, NF, D, V = (1.0, 4.0), 0.0, 5.0, (0.02, 3.0)


def test_every_wall_has_real_thickness_and_its_own_part() -> None:
    boxes = slab_boxes(U, NF, D, V)
    assert tuple(boxes) == PARTS
    for u, n, v in boxes.values():
        assert min(u[1] - u[0], n[1] - n[0], v[1] - v[0]) >= WALL_T - 1e-9


def test_floor_ceiling_and_back_sit_outside_the_room_volume() -> None:
    boxes = slab_boxes(U, NF, D, V)
    assert boxes["floor"][2][1] == pytest.approx(V[0])
    assert boxes["ceiling"][2][0] == pytest.approx(V[1])
    assert boxes["back"][1][1] == pytest.approx(NF - D)


def test_front_stays_open() -> None:
    for _, n, _ in slab_boxes(U, NF, D, V).values():
        assert n[1] <= NF + 1e-9
