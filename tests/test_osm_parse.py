import math

from your_package.osm.areas import Area
from your_package.osm.parse import parse_osm
from your_package.osm.project import Projector

AREA = Area("t", 35.0, 139.0, 100.0)
KX = 111194.92664455873 * math.cos(math.radians(35.0))
KY = 111194.92664455873


def pt(x: float, y: float) -> dict[str, float]:
    return {"lat": 35.0 + y / KY, "lon": 139.0 + x / KX}


def ring(*xy: tuple[float, float]) -> list[dict[str, float]]:
    return [pt(*p) for p in xy]


SQUARE_CCW = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]


def way(i: int, tags: dict[str, str], geometry: list[dict[str, float]]) -> dict:
    return {"type": "way", "id": i, "tags": tags, "geometry": geometry}


RAW = {
    "elements": [
        way(
            1,
            {"building": "retail", "height": "45 m", "building:levels": "3", "name": "A"},
            ring(*SQUARE_CCW),
        ),
        way(
            2,
            {"building": "yes", "building:levels": "4"},
            ring((20, 0), (20, 10), (30, 10), (30, 0), (20, 0)),
        ),
        way(3, {"building": "yes"}, ring((40, 0), (50, 0), (50, 10), (40, 10), (40, 0))),
        way(
            4,
            {"building": "yes", "height": "9"},
            ring((500, 500), (510, 500), (510, 510), (500, 510), (500, 500)),
        ),
        way(
            5,
            {"building": "yes", "height": "9"},
            ring((90, 0), (130, 0), (130, 10), (90, 10), (90, 0)),
        ),
        way(10, {"highway": "primary", "lanes": "4", "name": "R"}, ring((-50, 0), (50, 0))),
        way(11, {"highway": "residential"}, ring((-50, 5), (50, 5))),
        way(12, {"highway": "footway", "width": "3 m"}, ring((-50, 9), (50, 9))),
        way(13, {"highway": "footway", "footway": "crossing"}, ring((0, 0), (0, 5))),
        way(
            20,
            {"railway": "rail", "bridge": "yes", "layer": "1", "name": "L"},
            ring((0, -80), (0, 80)),
        ),
        {
            "type": "relation",
            "id": 30,
            "tags": {"type": "multipolygon", "building": "yes", "height": "20"},
            "members": [
                {"type": "way", "role": "outer", "geometry": ring((60, 0), (60, 10), (70, 10))},
                {"type": "way", "role": "outer", "geometry": ring((70, 10), (70, 0), (60, 0))},
                {"type": "way", "role": "inner", "geometry": ring((63, 2), (66, 2), (66, 5))},
            ],
        },
        {
            "type": "node",
            "id": 40,
            "lat": pt(0, 0)["lat"],
            "lon": pt(0, 0)["lon"],
            "tags": {"highway": "crossing"},
        },
    ]
}


def parse():
    return parse_osm(RAW, AREA)


def test_projection_origin_and_100m_east() -> None:
    proj = Projector(AREA)
    assert proj.to_local(35.0, 139.0) == (0.0, 0.0)
    x, y = proj.to_local(35.0, 139.0 + 100.0 / KX)
    assert abs(x - 100.0) < 1e-6 and abs(y) < 1e-6


def test_building_ring_is_ccw_and_open() -> None:
    a = next(b for b in parse().buildings if b.osm_id == 1)
    assert len(a.outline) == 4
    assert abs(a.area_m2 - 100.0) < 1e-3
    xs = [p[0] for p in a.outline]
    ys = [p[1] for p in a.outline]
    s = sum(xs[i] * ys[(i + 1) % 4] - xs[(i + 1) % 4] * ys[i] for i in range(4))
    assert s > 0
    assert abs(a.centroid[0] - 5.0) < 1e-3 and abs(a.centroid[1] - 5.0) < 1e-3


def test_clockwise_input_is_reversed() -> None:
    raw = {"elements": [way(7, {"building": "yes"}, ring((0, 0), (0, 10), (10, 10), (10, 0)))]}
    b = parse_osm(raw, AREA).buildings[0]
    xs, ys = zip(*b.outline, strict=True)
    s = sum(xs[i] * ys[(i + 1) % 4] - xs[(i + 1) % 4] * ys[i] for i in range(4))
    assert s > 0


def test_height_priority() -> None:
    by_id = {b.osm_id: b for b in parse().buildings}
    assert by_id[1].height_m == 45.0 and by_id[1].levels == 3.0
    assert by_id[2].height_m == 4 * 3.5 + 1.0
    assert by_id[3].height_m is None and by_id[3].levels is None


def test_outside_dropped_straddling_kept() -> None:
    ids = {b.osm_id for b in parse().buildings}
    assert 4 not in ids
    assert 5 in ids


def test_multipolygon_outer_only() -> None:
    rel = [b for b in parse().buildings if b.osm_id == 30]
    assert len(rel) == 1
    assert abs(rel[0].area_m2 - 100.0) < 1e-3 and rel[0].height_m == 20.0


def test_road_width_estimate_and_flags() -> None:
    data = parse()
    roads = {r.osm_id: r for r in data.roads}
    assert roads[10].width_m == 4 * 3.2
    assert roads[11].width_m == 6.0
    assert roads[12].width_m == 3.0 and roads[12].is_pedestrian
    assert not roads[10].is_pedestrian
    assert 13 not in roads


def test_rail_and_crossings() -> None:
    data = parse()
    rail = data.rails[0]
    assert rail.bridge and not rail.tunnel and rail.layer == 1 and rail.name == "L"
    assert sorted(c.kind for c in data.crossings) == ["crossing", "footway_crossing"]
