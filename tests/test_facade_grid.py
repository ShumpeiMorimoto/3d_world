import pytest

from your_package.bl.facade_grid import (
    GROUND_KINDS,
    UPPER_KINDS,
    FacePlan,
    bay_opening_u,
    east_plan,
    eave_z,
    face_extent,
    floor_bounds,
    openings,
    pier_u,
    room_depth,
    south_plan,
)
from your_package.bl.facade_layers import BAY_W, FLOOR_H, PIER_W

PLANS = (south_plan(), east_plan())


def test_floors_tile_without_gap_or_overlap() -> None:
    bounds = floor_bounds()
    assert bounds[0][0] == 0.0
    for (_, top), (bottom, _) in zip(bounds, bounds[1:], strict=False):
        assert top == pytest.approx(bottom)
    assert [b - a for a, b in bounds] == pytest.approx(list(FLOOR_H))
    assert eave_z() == pytest.approx(14.7)


@pytest.mark.parametrize("bays", [5, 8])
def test_piers_and_openings_tile_the_face(bays: int) -> None:
    cursor = face_extent(bays)[0]
    for k in range(bays):
        p0, p1 = pier_u(k)
        o0, o1 = bay_opening_u(k)
        assert p0 == pytest.approx(cursor)
        assert p1 == pytest.approx(o0)
        assert o1 - o0 == pytest.approx(BAY_W - PIER_W)
        cursor = o1
    assert pier_u(bays)[0] == pytest.approx(cursor)
    assert pier_u(bays)[1] == pytest.approx(face_extent(bays)[1])


@pytest.mark.parametrize("plan", PLANS, ids=lambda p: p.name)
def test_plan_covers_every_bay_with_known_kinds(plan: FacePlan) -> None:
    assert len(plan.ground) == plan.bays
    assert len(plan.upper) == len(FLOOR_H) - 1
    assert set(plan.ground) <= set(GROUND_KINDS)
    for row in plan.upper:
        assert len(row) == plan.bays
        assert set(row) <= set(UPPER_KINDS)


@pytest.mark.parametrize("plan", PLANS, ids=lambda p: p.name)
def test_openings_stay_inside_their_bay_and_floor(plan: FacePlan) -> None:
    rows = (plan.ground, *plan.upper)
    for floor, row in enumerate(rows):
        f0, f1 = floor_bounds()[floor]
        for bay, kind in enumerate(row):
            o0, o1 = bay_opening_u(bay)
            ops = openings(kind, floor, bay)
            for op in ops:
                assert o0 - 1e-9 <= op.u0 < op.u1 <= o1 + 1e-9
                assert f0 <= op.v0 < op.v1 <= f1 - 0.5
                assert all(op.v0 < t < op.v1 for t in op.transoms)
            for a, b in zip(ops, ops[1:], strict=False):
                assert a.u1 <= b.u0


def _rooms() -> list[tuple[str, int, tuple[float, float, float, float]]]:
    out = []
    s, e = south_plan(), east_plan()
    for floor, row in enumerate((s.ground, *s.upper)):
        for b, kind in enumerate(row):
            if kind not in ("solid", "blank"):
                d = room_depth(s, b, floor)
                out.append(("south", floor, (BAY_W * b, 0.4, BAY_W * (b + 1), 0.4 + d)))
    for floor, row in enumerate((e.ground, *e.upper)):
        for b, kind in enumerate(row):
            if kind not in ("solid", "blank"):
                d = room_depth(e, b, floor)
                y0 = 0.25 + BAY_W * b
                out.append(("east", floor, (23.85 - d, y0, 23.85, y0 + BAY_W)))
    return out


def test_rooms_of_the_two_faces_never_overlap() -> None:
    rooms = _rooms()
    for fa, a in ((f, r) for n, f, r in rooms if n == "south"):
        for fb, b in ((f, r) for n, f, r in rooms if n == "east"):
            if fa != fb:
                continue
            apart = a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
            assert apart, (fa, a, b)
