from math import hypot

from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_arch import ARCH, STREET_NAME, WALL_NEAR_M
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.osm.types import Building, OsmData, Road


def _shop(oid: int, y0: float, y1: float, x0: float, x1: float) -> Building:
    outline = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    return Building(oid, outline, 12.0, None, None, "yes", (x1 - x0) * (y1 - y0), (0, 0))


def _world(shops_from: float):
    street = Road(
        1, ((-5.0, 0.0), (80.0, 0.0)), "pedestrian", 6.0, False, False, 0, STREET_NAME, False, True
    )
    bs = (_shop(2, 6.0, 20.0, shops_from, 80.0), _shop(3, -20.0, -6.0, shops_from, 80.0))
    return plan_osm(OsmData(350.0, bs, (street,), (), ()))


def test_arch_goes_where_both_posts_are_next_to_walls() -> None:
    plan = _world(22.0)
    arch = next(a for a in plan.attachments if a.name == ARCH)
    d = hypot(arch.x, arch.y)
    assert 15.0 <= d <= 30.0
    walls = PolygonIndex([(b.osm_id, b.outline) for b in plan.buildings])
    for k in (-4.0, 4.0):
        assert walls.wall_distance((arch.x, arch.y + k), 10.0) <= WALL_NEAR_M


def test_arch_stays_in_the_open_when_no_spot_has_walls_close() -> None:
    plan = _world(60.0)
    arch = next(a for a in plan.attachments if a.name == ARCH)
    assert 10.0 <= hypot(arch.x, arch.y) <= 20.0
