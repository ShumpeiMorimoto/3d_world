from math import hypot

from tests.terrain_fixtures import field, tilted
from your_package.bl.osm_ground import FLAT
from your_package.bl.osm_ground_shape import PIT_FLOOR_M, RAIL_BAND_M, shape_field


def test_flat_ground_is_zero_everywhere() -> None:
    assert FLAT(12.0, -7.0) == 0.0
    assert FLAT.flat


def test_origin_height_is_subtracted() -> None:
    g = shape_field(tilted(0.0, base=15.2), [])
    assert abs(g.at(0.0, 0.0)) < 1e-9
    assert abs(g.at(60.0, -30.0)) < 1e-9


def test_rail_bank_is_levelled_to_the_surroundings() -> None:
    def bank(x: float, y: float) -> float:
        return 10.0 + (4.0 if abs(y) <= 10.0 else 0.0)

    rail = [((-100.0, 0.0), (100.0, 0.0))]
    raw = field(bank)
    shaped = shape_field(raw, rail)
    for x in (-50.0, 0.0, 50.0):
        assert raw.at(x, 0.0) - raw.at(0.0, 60.0) > 3.9
        assert abs(shaped.at(x, 0.0) - shaped.at(x, 80.0)) < 0.8


def test_ground_beyond_the_band_is_untouched_by_the_levelling() -> None:
    rail = [((-100.0, 0.0), (100.0, 0.0))]
    raw = field(lambda x, y: 0.02 * y)
    shaped = shape_field(raw, rail)
    far = RAIL_BAND_M + 25.0
    assert abs(shaped.at(0.0, far) - (raw.at(0.0, far) - raw.at(0.0, 0.0))) < 0.15


def test_pit_is_floored_below_the_origin() -> None:
    def pit(x: float, y: float) -> float:
        return 10.0 - (6.0 if hypot(x - 50.0, y + 50.0) < 20.0 else 0.0)

    shaped = shape_field(field(pit), [])
    assert min(shaped.values) >= PIT_FLOOR_M - 1e-9
    assert shaped.at(50.0, -50.0) < -1.0


def test_smoothing_keeps_the_mean_slope_of_a_hill_road() -> None:
    raw = tilted(0.05)
    shaped = shape_field(raw, [])
    run = 120.0
    rise = shaped.at(run / 2, 0.0) - shaped.at(-run / 2, 0.0)
    assert abs(rise / run - 0.05) / 0.05 < 0.1
