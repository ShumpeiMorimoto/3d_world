from math import hypot

import pytest

from tests.terrain_fixtures import field
from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_deck_profile import MAX_SLOPE, deck_profile, footbridge_z
from your_package.bl.osm_plan_types import Point

LINE: tuple[Point, ...] = ((-250.0, 0.0), (250.0, 0.0))


def _hill() -> Ground:
    return Ground(field(lambda x, y: 18.0 / (1 + 2.718281828 ** (-x / 40.0)), half=300.0))


def _steep() -> Ground:
    return Ground(
        field(lambda x, y: 0.2 * x if abs(x) < 20 else 4.0 * (1 if x > 0 else -1), half=300.0)
    )


def test_road_deck_keeps_a_constant_height_above_the_smoothed_ground() -> None:
    g = Ground(field(lambda x, y: 0.03 * x, half=300.0))
    at = deck_profile(LINE, g, 13.0)
    for s in range(100, 400, 25):
        assert at(float(s)) - g(-250.0 + s, 0.0) == pytest.approx(13.0, abs=0.01)


def test_road_deck_grade_never_exceeds_the_limit_on_a_steep_step() -> None:
    at = deck_profile(LINE, _steep(), 13.0)
    zs = [at(float(s)) for s in range(0, 500)]
    assert max(abs(b - a) for a, b in zip(zs, zs[1:], strict=False)) <= MAX_SLOPE + 1e-9
    assert MAX_SLOPE <= 0.05


def test_road_deck_stays_clear_above_a_hill() -> None:
    g = _hill()
    at = deck_profile(LINE, g, 13.0)
    gap = min(at(float(s)) - g(-250.0 + s, 0.0) for s in range(0, 500, 5))
    assert gap > 1.4 + 2.0


def test_road_deck_on_flat_ground_is_the_offset() -> None:
    at = deck_profile(LINE, Ground(field(lambda x, y: 0.0, half=300.0)), 13.0)
    assert at(0.0) == at(250.0) == at(499.0) == 13.0
    assert hypot(1, 0) == 1.0
    assert FLAT.flat


def test_footbridge_deck_is_the_higher_end_plus_the_offset() -> None:
    g = Ground(field(lambda x, y: 0.05 * x, half=300.0))
    pts: tuple[Point, ...] = ((-40.0, 0.0), (60.0, 0.0))
    assert footbridge_z(pts, g, 5.5) == pytest.approx(5.5 + 3.0)
    assert footbridge_z(pts[::-1], g, 5.5) == pytest.approx(5.5 + 3.0)
