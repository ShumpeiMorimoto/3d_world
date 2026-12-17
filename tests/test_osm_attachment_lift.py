import pytest

from tests.terrain_fixtures import tilted_ground
from your_package.bl.osm_ground import FLAT
from your_package.bl.osm_plan_lift import lift_attachments
from your_package.bl.osm_plan_types import Attach


def test_ground_thing_gains_the_ground_height_at_its_spot() -> None:
    g = tilted_ground(0.05)
    out = lift_attachments((Attach("lamp", 40.0, 7.0, 0.0, 0.0),), {}, g)
    assert out[0].z == pytest.approx(2.0)


def test_building_thing_follows_the_floor_not_the_ground_below_it() -> None:
    g = tilted_ground(0.05)
    a = Attach("sign", 40.0, 7.0, 5.0, 0.0, anchor=9)
    assert lift_attachments((a,), {9: 1.25}, g)[0].z == pytest.approx(6.25)


def test_fixed_thing_stays_where_it_was() -> None:
    g = tilted_ground(0.05)
    a = Attach("catenary_mast", 40.0, 7.0, 8.0, 0.0, fixed=True)
    assert lift_attachments((a,), {}, g)[0].z == 8.0


def test_flat_ground_returns_the_same_objects() -> None:
    items = (Attach("a", 1.0, 2.0, 3.0, 0.0), Attach("b", 1.0, 2.0, 3.0, 0.0, anchor=1))
    assert lift_attachments(items, {1: 5.0}, FLAT) == items
