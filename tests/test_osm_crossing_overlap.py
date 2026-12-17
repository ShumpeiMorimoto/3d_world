from your_package.bl.osm_geo_roads import crossing_stripes
from your_package.bl.osm_geo_stripes import stripes_overlap, visible_stripes
from your_package.bl.osm_plan import plan_osm
from your_package.osm.types import Crossing, OsmData, Road


def _crossings(*ways: tuple[float, float, float, float]):
    roads = (
        Road(1, ((-60.0, 0.0), (60.0, 0.0)), "primary", 30.0, False, False, 0, None, False, False),
    )
    cs = tuple(
        Crossing(10 + i, "footway_crossing", ((x0, y0), (x1, y1)))
        for i, (x0, y0, x1, y1) in enumerate(ways)
    )
    return plan_osm(OsmData(350.0, (), roads, (), cs)).crossings


def _pairs(stripes):
    return [
        (a, b) for i, a in enumerate(stripes) for b in stripes[i + 1 :] if stripes_overlap(a, b)
    ]


def test_crossing_through_the_middle_of_a_longer_one_is_not_drawn_twice() -> None:
    cs = _crossings((-15.0, 0.0, 15.0, 0.0), (0.0, -6.0, 0.0, 6.0))
    assert len(cs) == 2
    raw = [s for c in cs for s in crossing_stripes(c)]
    assert _pairs(raw)
    seen = visible_stripes(cs)
    assert not _pairs(seen)
    longest = max(cs, key=lambda c: c.length)
    assert len(seen) >= len(crossing_stripes(longest))


def test_mostly_covered_crossing_leaves_no_fragments() -> None:
    cs = _crossings((-15.0, 0.0, 15.0, 0.0), (0.0, -6.0, 0.0, 6.0))
    short = min(cs, key=lambda c: c.length)
    kept = set(visible_stripes(cs))
    assert not kept & set(crossing_stripes(short))


def test_separate_crossings_keep_every_stripe() -> None:
    cs = _crossings((-20.0, -3.0, -20.0, 3.0), (20.0, -3.0, 20.0, 3.0))
    assert len(visible_stripes(cs)) == sum(len(crossing_stripes(c)) for c in cs)
