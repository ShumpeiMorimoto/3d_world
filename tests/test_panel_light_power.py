import math

from your_package.bl.panel_light import CEILING, PANEL_AREA, SHOP, panel_intensity, spot_watts


def test_lambertian_panel_on_axis_intensity_is_radiance_times_area() -> None:
    assert math.isclose(PANEL_AREA, 0.72)
    assert math.isclose(panel_intensity(SHOP.strength), 14.0 * 0.72)
    assert math.isclose(panel_intensity(CEILING.strength), 3.0 * 0.72)


def test_spot_watts_round_trip_to_candela_in_compat_export() -> None:
    assert math.isclose(spot_watts(1.0) / (4.0 * math.pi), 1.0)
