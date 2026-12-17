from math import atan, cos, degrees, radians, sin

import pytest

from tests.terrain_fixtures import field
from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_lift import lift_attachments
from your_package.bl.osm_plan_types import Attach


def _slope() -> Ground:
    return Ground(field(lambda x, y: 0.05 * x, half=200.0))


def test_car_pitches_with_the_ground_difference_between_its_ends() -> None:
    a = Attach("car", 20.0, 3.0, 0.06, 90.0, span=4.5)
    out = lift_attachments((a,), {}, _slope())[0]
    assert out.tilt_x_deg == pytest.approx(-degrees(atan(0.05)))
    assert out.tilt_y_deg == 0.0
    assert out.z == pytest.approx(0.06 + 0.05 * 20.0)


def test_car_driving_downhill_pitches_the_other_way() -> None:
    a = Attach("car", 20.0, 3.0, 0.06, -90.0, span=4.5)
    assert lift_attachments((a,), {}, _slope())[0].tilt_x_deg == pytest.approx(degrees(atan(0.05)))


def test_car_across_the_slope_is_not_pitched() -> None:
    a = Attach("car", 20.0, 3.0, 0.06, 0.0, span=4.5)
    assert lift_attachments((a,), {}, _slope())[0].tilt_x_deg == pytest.approx(0.0, abs=1e-9)


def test_rail_piece_tilts_about_its_own_lengthwise_axis() -> None:
    a = Attach("rail", 20.0, 3.0, 0.0, 0.0, span=2.0, along_x=True)
    out = lift_attachments((a,), {}, _slope())[0]
    assert out.tilt_y_deg == pytest.approx(-degrees(atan(0.05)))
    assert out.tilt_x_deg == 0.0


def test_ends_of_a_tilted_car_lie_on_the_ground_line() -> None:
    a = Attach("car", 20.0, 3.0, 0.0, -90.0, span=4.5)
    out = lift_attachments((a,), {}, _slope())[0]
    r = radians(out.rot_deg)
    t = radians(out.tilt_x_deg)
    front = (out.x + sin(r) * 2.25 * cos(t), out.y - cos(r) * 2.25 * cos(t))
    z_front = out.z - sin(t) * 2.25
    assert z_front == pytest.approx(_slope()(*front))


def test_flat_ground_leaves_a_sized_attachment_unchanged() -> None:
    a = Attach("car", 20.0, 3.0, 0.06, 10.0, span=4.5)
    assert lift_attachments((a,), {}, FLAT) == (a,)
