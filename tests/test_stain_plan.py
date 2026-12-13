import pytest

from your_package.bl.facade_block import BUILDINGS, faces
from your_package.bl.facade_grid import bay_opening_u, eave_z, openings
from your_package.bl.facade_layers import PLINTH_H, WALL_FRONT
from your_package.bl.facade_stains import LIFT, Stain, plan_stains


def _all() -> list[tuple[str, int, list[Stain]]]:
    return [
        (s.name, i, plan_stains(f.plan, 100 + i)) for s in BUILDINGS for i, f in enumerate(faces(s))
    ]


def test_same_seed_gives_same_stains() -> None:
    plan = faces(BUILDINGS[0])[0].plan
    assert plan_stains(plan, 3) == plan_stains(plan, 3)
    assert plan_stains(plan, 3) != plan_stains(plan, 4)


def test_stains_are_sparse_not_everywhere() -> None:
    plan = faces(BUILDINGS[0])[0].plan
    windows = sum(
        len(openings(k, f, b))
        for f in range(1, plan.floors)
        for b, k in enumerate(plan.upper[f - 1])
    )
    count = len(plan_stains(plan, 9))
    assert 0 < count < 2.5 * windows


def test_stains_stay_in_front_of_the_wall_and_inside_the_face() -> None:
    for name, i, stains in _all():
        for s in stains:
            assert s.n > WALL_FRONT, (name, i)
            assert s.n == pytest.approx(WALL_FRONT + LIFT) or s.n == pytest.approx(0.06 + LIFT)
            assert s.u0 < s.u1 and s.v0 < s.v1


def test_stains_never_cover_a_window_opening() -> None:
    for spec in BUILDINGS:
        for k, face in enumerate(faces(spec)):
            plan = face.plan
            for s in plan_stains(plan, 100 + k):
                if s.n > 0.0:
                    continue
                for floor in range(plan.floors):
                    row = plan.ground if floor == 0 else plan.upper[floor - 1]
                    for bay, kind in enumerate(row):
                        for op in openings(kind, floor, bay):
                            overlap_u = s.u0 < op.u1 and s.u1 > op.u0
                            overlap_v = s.v0 < op.v1 and s.v1 > op.v0
                            assert not (overlap_u and overlap_v), (spec.name, plan.name, s, op)


def test_base_dirt_rises_from_the_ground_and_stays_on_the_plinth() -> None:
    plan = faces(BUILDINGS[0])[0].plan
    dirt = [s for s in plan_stains(plan, 5) if s.flip]
    assert dirt
    for s in dirt:
        assert s.v0 == pytest.approx(0.0)
        assert s.v1 <= PLINTH_H
        assert any(
            bay_opening_u(b)[0] <= s.u0 and s.u1 <= bay_opening_u(b)[1] for b in range(plan.bays)
        )


def test_parapet_streaks_hang_from_the_coping() -> None:
    plan = faces(BUILDINGS[0])[0].plan
    top = eave_z(plan.floors) + 0.85
    assert any(s.v1 == pytest.approx(top) for s in plan_stains(plan, 5))
