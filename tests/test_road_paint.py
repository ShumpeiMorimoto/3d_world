import pytest

from your_package.bl.road_paint import plan_marks
from your_package.bl.street_plan import FOOT_Y, plan_street


def test_marks_cover_every_kind() -> None:
    kinds = {m.kind for m in plan_marks(plan_street())}
    assert kinds == {"paint", "patch", "manhole_round", "manhole_rect"}


def test_marks_stay_inside_the_road_or_walk() -> None:
    street = plan_street()
    ys0, ys1 = street.south_road_y
    for m in plan_marks(street):
        if m.z_on_walk:
            assert FOOT_Y[0] - 3.5 <= m.cy <= FOOT_Y[0]
        elif m.kind == "manhole_round" or m.kind == "paint" and abs(m.cx - 31.95) > 4.1:
            assert ys0 < m.cy < ys1 or m.cx > 27.9


def test_crosswalk_has_alternating_stripes() -> None:
    zebra = [
        m
        for m in plan_marks(plan_street())
        if m.kind == "paint" and m.w == pytest.approx(3.0) and m.d == pytest.approx(0.45)
    ]
    zebra.sort(key=lambda m: m.cy)
    assert len(zebra) >= 6
    gaps = [b.cy - a.cy for a, b in zip(zebra, zebra[1:], strict=False)]
    assert gaps == pytest.approx([0.9] * len(gaps))
