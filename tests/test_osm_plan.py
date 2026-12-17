import json
import math
from pathlib import Path

import pytest

from your_package.bl.coded.palette import PAL
from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_building import build_building
from your_package.bl.osm_geo_shop import MIN_SHOP_M
from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_style import building_rng, classify, fill_height
from your_package.bl.osm_plan_types import BuildingPlan
from your_package.bl.trim_rows import ROWS, SHEET_H, SHOP_ROWS
from your_package.osm.areas import get_area
from your_package.osm.parse import parse_osm
from your_package.osm.types import Building, Crossing, OsmData, Road

REAL = Path(__file__).resolve().parents[1] / ".cache" / "osm" / "shibuya.json"


def rect(x0: float, y0: float, x1: float, y1: float) -> tuple[tuple[float, float], ...]:
    return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def bld(oid: int, outline, height=None, levels=None, part=False) -> Building:
    xs = [p[0] for p in outline]
    ys = [p[1] for p in outline]
    area = (max(xs) - min(xs)) * (max(ys) - min(ys))
    c = (sum(xs) / len(xs), sum(ys) / len(ys))
    return Building(oid, outline, height, levels, None, "yes", area, c, part)


def road(oid: int, pts, highway="tertiary", width=8.0, **kw) -> Road:
    base = {"bridge": False, "tunnel": False, "layer": 0}
    base.update(kw)
    return Road(
        oid,
        tuple(pts),
        highway,
        width,
        base["bridge"],
        base["tunnel"],
        base["layer"],
        None,
        False,
        highway in ("pedestrian", "footway"),
    )


def data(buildings=(), roads=(), crossings=()) -> OsmData:
    return OsmData(350.0, tuple(buildings), tuple(roads), (), tuple(crossings))


def test_height_fill_is_seeded_and_reproducible() -> None:
    a = fill_height(None, None, building_rng(4242))
    b = fill_height(None, None, building_rng(4242))
    assert a == b
    floors = {fill_height(None, None, building_rng(i))[1] for i in range(200)}
    assert floors == set(range(3, 8))
    assert fill_height(30.0, None, building_rng(1))[0] == 30.0
    assert fill_height(None, 5.0, building_rng(1)) == (18.5, 5)


def test_plan_is_identical_across_runs_and_orderings() -> None:
    bs = [bld(i, rect(i * 30, 0, i * 30 + 12, 10)) for i in range(1, 6)]
    p1 = plan_osm(data(bs))
    p2 = plan_osm(data(reversed(bs)))
    by_id = {b.osm_id: b for b in p2.buildings}
    assert all(by_id[b.osm_id] == b for b in p1.buildings)
    assert all(3 * 3.5 <= b.height <= 7 * 3.5 + 1.0 for b in p1.buildings)


def test_street_party_and_back_edges() -> None:
    a = bld(1, rect(0, 0, 10, 30))
    b = bld(2, rect(10, 0, 20, 30))
    r = road(9, [(-30, 34), (50, 34)], width=6.0)
    plan = plan_osm(data([a, b], [r]))
    pa = next(p for p in plan.buildings if p.osm_id == 1)
    edges = {(round(pa.outline[i][0]), round(pa.outline[i][1])): pa.roles[i] for i in range(4)}
    assert edges == {(0, 0): "back", (10, 0): "party", (10, 30): "street", (0, 30): "back"}


def test_tunnel_and_negative_layer_dropped_bridge_listed_steps_ignored() -> None:
    roads = [
        road(1, [(0, 0), (50, 0)]),
        road(2, [(0, 5), (50, 5)], tunnel=True),
        road(3, [(0, 10), (50, 10)], layer=-1),
        road(4, [(0, 15), (50, 15)], highway="motorway", bridge=True, layer=2),
        road(5, [(0, 20), (50, 20)], highway="steps"),
        road(6, [(0, 25), (50, 25)], highway="footway"),
    ]
    plan = plan_osm(data(roads=roads))
    assert {r.osm_id for r in plan.roads} == {1}
    assert {r.kind for r in plan.roads} == {"car"}
    assert [r.osm_id for r in plan.elevated] == [4]


def test_road_through_building_is_cut() -> None:
    roads = [road(1, [(-40, 0), (40, 0)])]
    plan = plan_osm(data([bld(1, rect(-10, -10, 10, 10))], roads))
    assert len(plan.roads) == 2
    xs = [p[0] for r in plan.roads for p in r.points]
    assert not any(-9.0 < x < 9.0 for x in xs)


def cw(oid: int, *pts: tuple[float, float]) -> Crossing:
    return Crossing(oid, "footway_crossing", tuple(pts))


SIDES = (
    cw(1, (-12, 17), (12, 17)),
    cw(2, (-12, -17), (12, -17)),
    cw(3, (-20, -10), (-20, 10)),
    cw(4, (20, -10), (20, 10)),
)


def test_crossing_node_on_road_becomes_a_perpendicular_band() -> None:
    node = Crossing(7, "crossing", ((100.0, 0.0),))
    plan = plan_osm(data(roads=[road(1, [(0, 0), (200, 0)], width=8.0)], crossings=(node,)))
    band = next(c for c in plan.crossings if c.source == "node")
    assert abs(math.sin(math.radians(band.angle_deg))) == pytest.approx(1.0)
    assert band.length >= 8.0


@pytest.mark.parametrize(
    ("height", "area", "style"),
    [
        (80.0, 300.0, "tower"),
        (10.0, 3000.0, "low_roof"),
        (40.0, 1500.0, "commercial"),
        (40.0, 200.0, "zakkyo"),
        (14.0, 3000.0, "zakkyo"),
        (9.0, 100.0, "zakkyo"),
    ],
)
def test_style_split(height: float, area: float, style: str) -> None:
    assert classify(height, area) == style


def test_part_hidden_under_taller_main_but_shown_when_taller() -> None:
    main = bld(1, rect(0, 0, 30, 30), height=40.0)
    low = bld(2, rect(5, 5, 15, 15), height=20.0, part=True)
    tall = bld(3, rect(18, 18, 28, 28), height=90.0, part=True)
    plan = plan_osm(data([main, low, tall]))
    drawn = {p.osm_id: p.drawn for p in plan.buildings}
    assert drawn == {1: True, 2: False, 3: True}


def _plan_for(style_height: float, outline, near: bool = True) -> BuildingPlan:
    b = bld(11, outline, height=style_height)
    r = road(1, [(-50, -3), (80, -3)], width=6.0)
    p = plan_osm(data([b], [r]), origin=(0.0, 0.0) if near else (900.0, 900.0))
    return p.buildings[0]


@pytest.mark.parametrize("height", [9.0, 18.0, 40.0, 100.0])
def test_street_edges_have_a_shopfront_band_and_known_colours(height: float) -> None:
    outline = rect(0, 0, 40, 25) if height in (9.0, 40.0) else rect(0, 0, 14, 20)
    plan = _plan_for(height, outline)
    buf = MeshBuf()
    build_building(plan, buf)
    assert set(buf.colors) <= set(PAL)
    n = len(plan.outline)
    street = [i for i in range(n) if plan.roles[i] == "street"]
    assert street
    for i in street:
        a, b = plan.outline[i], plan.outline[(i + 1) % n]
        if math.hypot(b[0] - a[0], b[1] - a[1]) < MIN_SHOP_M:
            continue
        colours = set()
        for face, colour in zip(buf.faces, buf.colors, strict=True):
            vs = [buf.verts[k] for k in face]
            on_edge = all(_dist(v, a, b) < 0.3 for v in vs)
            if on_edge and max(v[2] for v in vs) <= 3.5 and min(v[2] for v in vs) < 2.5:
                colours.add(colour)
        assert colours - {plan.wall}
        assert _shop_trim_faces(buf, a, b)


def _shop_trim_faces(buf: MeshBuf, a, b) -> int:
    shop_vs = [
        (1.0 - ROWS[name].y1 / SHEET_H - 1e-9, 1.0 - ROWS[name].y0 / SHEET_H + 1e-9)
        for name in SHOP_ROWS
    ]
    n = 0
    for face in buf.trim.faces:
        vs = [buf.trim.verts[k] for k in face]
        v = [buf.trim.uvs[k][1] for k in face]
        in_row = any(lo <= min(v) and max(v) <= hi for lo, hi in shop_vs)
        if in_row and all(_dist(p, a, b) < 0.3 for p in vs) and max(p[2] for p in vs) <= 3.5:
            n += 1
    return n


def _dist(v: tuple[float, float, float], a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((v[0] - a[0]) * dx + (v[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(v[0] - a[0] - t * dx, v[1] - a[1] - t * dy)


def test_far_building_uses_fewer_faces_than_near() -> None:
    outline = rect(0, 0, 30, 20)
    near, far = MeshBuf(), MeshBuf()
    build_building(_plan_for(25.0, outline, True), near)
    build_building(_plan_for(25.0, outline, False), far)
    assert far.tris() < near.tris()


@pytest.mark.skipif(not REAL.exists(), reason="no .cache/osm/shibuya.json")
def test_real_shibuya_plan() -> None:
    d = parse_osm(json.loads(REAL.read_text(encoding="utf-8")), get_area("shibuya"))
    plan = plan_osm(d)
    assert len(plan.buildings) == len(d.buildings) >= 806
    assert len({b.osm_id for b in plan.buildings}) == len(plan.buildings)
    assert len([c for c in plan.crossings if math.hypot(c.x, c.y) <= 40.0]) >= 6
    assert plan.elevated
    assert all(r.osm_id not in {e.osm_id for e in plan.elevated} for r in plan.roads)
