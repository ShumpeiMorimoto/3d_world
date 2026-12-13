from your_package.bl.city_layout import plan_city
from your_package.bl.sign_layout import JAPANESE, LATIN, plan_signs, side_geometry

PLAN = plan_city(11)
SIGNS = plan_signs(PLAN, 5, 30)


def test_signs_fit_on_their_wall() -> None:
    assert len(SIGNS) >= 30
    for s in SIGNS:
        tower = PLAN.towers[s.tower]
        wall, a0, a1 = side_geometry(tower, s.side)
        assert s.wall == wall and s.side in tower.street_sides
        span = 0.4 if s.kind == "blade" else s.width
        assert a0 <= s.along - span / 2 and s.along + span / 2 <= a1
        assert s.z0 >= 4.0 and s.z1 <= tower.tiers[0].z1
        assert s.text in LATIN + JAPANESE


def test_signs_on_one_wall_never_overlap() -> None:
    for i, a in enumerate(SIGNS):
        for b in SIGNS[i + 1 :]:
            if (a.tower, a.side) != (b.tower, b.side):
                continue
            sa = 0.4 if a.kind == "blade" else a.width
            sb = 0.4 if b.kind == "blade" else b.width
            apart_along = abs(a.along - b.along) >= (sa + sb) / 2
            apart_z = a.z1 <= b.z0 or b.z1 <= a.z0
            assert apart_along or apart_z


def test_all_kinds_present_and_light_budget() -> None:
    assert {s.kind for s in SIGNS} == {"board", "blade", "vision"}
    assert sum(s.light for s in SIGNS) == 30
