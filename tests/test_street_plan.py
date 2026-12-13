import pytest

from your_package.bl.street_plan import (
    CURB_H,
    CURB_W,
    FOOT_X,
    FOOT_Y,
    GUTTER_W,
    ROAD_W,
    SIDEWALK_W,
    Rect,
    plan_street,
)

PLAN = plan_street()


def test_sidewalk_in_front_of_building_is_3_5m() -> None:
    nw = PLAN.paves[0]
    assert FOOT_Y[0] - nw.y0 == pytest.approx(SIDEWALK_W)
    street_x = PLAN.east_road_x[0] - CURB_W
    assert street_x - FOOT_X[1] == pytest.approx(SIDEWALK_W)


def test_building_stands_on_paving() -> None:
    nw = PLAN.paves[0]
    for x, y in ((FOOT_X[0], FOOT_Y[0]), (FOOT_X[1], FOOT_Y[1]), (FOOT_X[1], FOOT_Y[0])):
        assert nw.contains(x, y)


def test_road_is_one_road_wide_and_curb_is_low() -> None:
    assert PLAN.south_road_y[1] - PLAN.south_road_y[0] == pytest.approx(ROAD_W)
    assert PLAN.east_road_x[1] - PLAN.east_road_x[0] == pytest.approx(ROAD_W)
    assert abs(CURB_H - 0.15) < 1e-9


def _overlap(a: Rect, b: Rect) -> bool:
    return a.x0 < b.x1 and b.x0 < a.x1 and a.y0 < b.y1 and b.y0 < a.y1


def test_paving_and_curbs_never_overlap() -> None:
    solids = [*PLAN.paves, *PLAN.curbs]
    for i, a in enumerate(solids):
        for b in solids[i + 1 :]:
            assert not _overlap(a, b), (a, b)


def test_gutters_lie_on_the_road_beside_a_curb() -> None:
    for g in PLAN.gutters:
        assert min(g.w, g.d) == pytest.approx(GUTTER_W)
        assert not any(_overlap(g, p) for p in PLAN.paves)
        assert not any(_overlap(g, c) for c in PLAN.curbs)
