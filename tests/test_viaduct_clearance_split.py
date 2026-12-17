import pytest

from tests.terrain_fixtures import field
from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_viaduct import build_viaduct
from your_package.bl.osm_geo_viaduct_foot import SINK_M
from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_types import Point, Viaduct
from your_package.bl.osm_plan_viaduct_bundle import make_bundle
from your_package.bl.osm_plan_viaduct_clearance import OPEN_MIN_M, split_piece

Z, THICK = 12.0, 1.2


def _bundle():
    chain: tuple[Point, ...] = ((0.0, 0.0), (240.0, 0.0))
    b = make_bundle([chain])
    assert b is not None
    return b


def _slope(k: float) -> Ground:
    return Ground(field(lambda x, y: k * x, half=400.0))


def _split(g: Ground) -> list[Viaduct]:
    b = _bundle()
    return split_piece(b, "metro", b.s0, b.s1, Z, THICK, 12.0, (True, True), g)[0]


def test_rail_deck_height_is_untouched_by_the_ground() -> None:
    assert {v.z for v in _split(_slope(0.05))} == {Z}
    assert all(not v.zs for v in _split(_slope(0.05)))


def test_flat_ground_gives_one_open_piece_without_portals() -> None:
    out = _split(FLAT)
    assert len(out) == 1
    assert out[0].mode == "open"
    assert out[0].portal == (False, False)


def test_tight_underside_becomes_a_solid_wall_and_roomy_underside_stays_on_piers() -> None:
    out = _split(_slope(0.05))
    modes = [v.mode for v in out]
    assert modes[0] == "open"
    assert "retain" in modes
    for v in out:
        gap = min(Z - THICK - 0.05 * x for x, _ in v.points)
        if v.mode == "retain":
            assert gap < OPEN_MIN_M + 0.5
        else:
            assert gap >= OPEN_MIN_M - 0.5


def test_line_ends_with_one_portal_before_the_underside_would_dip_under_the_ground() -> None:
    out = _split(_slope(0.05))
    assert sum(v.portal[1] for v in out) == 1
    assert sum(v.portal[0] for v in out) == 0
    last = out[-1]
    assert last.portal[1]
    assert 0.05 * last.points[-1][0] <= Z - THICK + 0.1
    assert all(0.05 * x <= Z - THICK + 0.1 for v in out for x, _ in v.points)


def test_portal_adds_a_dark_mouth_to_the_geometry() -> None:
    out = _split(_slope(0.05))
    with_portal, without = MeshBuf(), MeshBuf()
    v = out[-1]
    build_viaduct(v, with_portal, _slope(0.05))
    from dataclasses import replace

    build_viaduct(replace(v, portal=(False, False)), without, _slope(0.05))
    assert "char" in with_portal.colors
    assert "char" not in without.colors


def test_pier_feet_sit_on_the_ground() -> None:
    g = _slope(0.04)
    pts = tuple((12.0 * k, 0.0) for k in range(6))
    v = Viaduct("footbridge", pts, 4.0, 10.0, halves=(2.0,) * 6, caps=(True, True))
    buf = MeshBuf()
    build_viaduct(v, buf, g)
    for k in (0, 3, 5):
        x = 12.0 * k
        low = min(z for vx, vy, z in buf.verts if abs(vx - x) < 0.5 and abs(vy) < 0.5)
        assert low == pytest.approx(g(x, 0.0) - SINK_M)
