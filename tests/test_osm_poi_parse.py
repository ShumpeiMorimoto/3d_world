from your_package.osm.areas import Area
from your_package.osm.parse import parse_osm

AREA = Area("t", 35.0, 139.0, 100.0)


def node(i: int, tags: dict[str, str], dx: float = 0.0) -> dict:
    return {"type": "node", "id": i, "tags": tags, "lat": 35.0, "lon": 139.0 + dx}


def test_point_kinds_are_collected_and_unrelated_nodes_dropped() -> None:
    raw = {
        "elements": [
            node(1, {"natural": "tree"}),
            node(2, {"highway": "street_lamp"}),
            node(3, {"tourism": "artwork", "name": "忠犬ハチ公像"}),
            node(4, {"railway": "subway_entrance"}),
            node(5, {"amenity": "bench"}),
            node(6, {"shop": "kiosk"}),
            node(7, {"natural": "tree"}, dx=0.0002),
        ]
    }
    pois = parse_osm(raw, AREA).pois
    assert sorted(p.kind for p in pois) == [
        "artwork",
        "bench",
        "street_lamp",
        "subway_entrance",
        "tree",
        "tree",
    ]
    assert next(p for p in pois if p.kind == "artwork").name == "忠犬ハチ公像"
    assert all(p.osm_id != 6 for p in pois)
