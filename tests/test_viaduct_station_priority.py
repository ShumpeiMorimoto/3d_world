from tests.viaduct_world import STATION_ID, edges, needs_real, world
from your_package.bl.osm_plan_geom import point_in_polygon

pytestmark = needs_real


def test_rail_viaduct_and_tracks_stop_at_the_station_building() -> None:
    data, plan = world()
    outline = next(b.outline for b in data.buildings if b.osm_id == STATION_ID)
    jr = [v for v in plan.viaducts if v.kind.startswith("jr_")]
    assert jr
    for v in jr:
        left, right = edges(v)
        pts = [*left, *right, *v.points, *(p for t in v.tracks for p in t)]
        assert not any(point_in_polygon(p, outline) for p in pts), v.kind


def test_rail_viaduct_covers_the_line_north_of_the_station() -> None:
    _, plan = world()
    ys = [p[1] for v in plan.viaducts if v.kind.startswith("jr_") for p in v.points]
    assert min(ys) < 0.0 and max(ys) > 300.0
