from dataclasses import replace

import pytest

from tests.test_osm_plan import bld, data, rect, road
from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_building import build_building
from your_package.bl.osm_geo_tower import BASE_MAX_M, CROWN_M
from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_style import PARAPET_M
from your_package.bl.trim_rows import CURTAIN_FLOOR_M, ROWS

WHITISH = frozenset({"silver", "pearl", "white", "ice", "wall_lt", "plaster", "glass"})


def _tower(osm_id: int, height: float = 120.0):
    b = bld(osm_id, rect(0, 0, 30, 30), height=height)
    return plan_osm(data([b], [road(1, [(-50, -3), (80, -3)], width=6.0)])).buildings[0]


def _zs(buf: MeshBuf, color: str) -> list[float]:
    return [
        v[2]
        for face, c in zip(buf.faces, buf.colors, strict=True)
        if c == color
        for v in (buf.verts[k] for k in face)
    ]


@pytest.mark.parametrize("osm_id", range(1, 40))
def test_every_tower_has_dark_glass_a_base_a_crown_and_strong_lines(osm_id: int) -> None:
    plan = _tower(osm_id)
    assert plan.style == "tower"
    if not plan.landmark:
        assert plan.wall not in WHITISH
    assert plan.look.base != plan.wall
    assert plan.look.crown != plan.wall
    assert plan.look.mull_w >= 0.4
    assert plan.look.mull_pitch >= 4.0
    assert plan.look.spandrel_step >= 3


def test_tower_geometry_has_podium_crown_and_floor_bands_every_few_floors() -> None:
    plan = _tower(7)
    buf = MeshBuf()
    build_building(plan, buf)
    roof = plan.height - PARAPET_M
    base_z = [z for z in _zs(buf, plan.look.base) if z < roof]
    assert base_z
    assert max(base_z) <= BASE_MAX_M + 1e-6
    crown_z = _zs(buf, plan.look.crown)
    assert max(crown_z) == pytest.approx(plan.height)
    assert min(z for z in crown_z if z > BASE_MAX_M + 1.0) >= roof - CROWN_M - 1e-6
    curtain = [ROWS[n] for n in ("tw_fine", "tw_mid", "tw_wide")]
    glass_z = [
        buf.trim.verts[k][2]
        for face in buf.trim.faces
        if any(r.contains_v(buf.trim.uvs[face[0]][1]) for r in curtain)
        for k in face
    ]
    assert min(glass_z) >= BASE_MAX_M - 1e-6
    assert max(glass_z) == pytest.approx(roof - CROWN_M)
    floor_lines = (max(glass_z) - min(glass_z)) / CURTAIN_FLOOR_M
    assert 4 <= floor_lines <= plan.floors


def test_tower_party_edges_get_the_same_facade_as_street_edges() -> None:
    plan = _tower(7)
    walled = replace(plan, roles=("party",) * len(plan.outline))
    buf = MeshBuf()
    build_building(walled, buf)
    assert plan.look.base in buf.colors
    assert plan.look.crown in buf.colors
