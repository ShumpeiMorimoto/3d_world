from your_package.bl.osm_plan import plan_osm
from your_package.osm.types import Crossing, OsmData, Road


def _plan(*ways: tuple[float, float, float, float]):
    roads = (
        Road(1, ((-30.0, 0.0), (30.0, 0.0)), "primary", 12.0, False, False, 0, None, False, False),
    )
    cs = tuple(
        Crossing(10 + i, "footway_crossing", ((x0, y0), (x1, y1)))
        for i, (x0, y0, x1, y1) in enumerate(ways)
    )
    return plan_osm(OsmData(350.0, (), roads, (), cs)).crossings


def test_same_place_same_direction_collapses_to_one() -> None:
    assert len(_plan((5.0, -6.0, 5.0, 6.0), (5.2, -6.0, 5.2, 6.1))) == 1


def test_different_place_or_direction_is_kept() -> None:
    assert len(_plan((5.0, -6.0, 5.0, 6.0), (15.0, -6.0, 15.0, 6.0))) == 2
    assert len(_plan((5.0, -6.0, 5.0, 6.0), (-6.0, 0.0, 16.0, 0.0))) == 2
