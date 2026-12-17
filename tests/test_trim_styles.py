import random
from math import hypot

import pytest

from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_building import build_building
from your_package.bl.osm_geo_edge import Edge
from your_package.bl.osm_geo_facade import FACADES
from your_package.bl.osm_geo_trim_facade import trim_applies, trim_walls
from your_package.bl.osm_geo_trim_glass import glass_tint
from your_package.bl.osm_geo_trim_tower import curtain_row
from your_package.bl.osm_plan_types import BuildingPlan, Look, Style
from your_package.bl.trim_rows import CURTAIN_H, ROWS, SHEET_H
from your_package.bl.trim_tint import GLASS_TINTS

BASELINE_FACADE_TRIS: dict[str, int] = {
    "zakkyo": 340,
    "tower": 164,
    "commercial": 88,
    "panel": 352,
    "low_roof": 128,
}
HEIGHTS = {"zakkyo": 19.0, "tower": 120.0, "commercial": 36.0, "panel": 30.0, "low_roof": 11.0}
FLOORS = {"zakkyo": 5, "tower": 30, "commercial": 9, "panel": 8, "low_roof": 3}
STYLES: tuple[Style, ...] = ("zakkyo", "tower", "commercial", "panel", "low_roof")


def style_plan(style: Style, seed: int = 7, near: bool = True) -> BuildingPlan:
    tall = style == "tower"
    return BuildingPlan(
        osm_id=seed,
        seed=seed,
        outline=((0.0, 0.0), (30.0, 0.0), (30.0, 12.0), (0.0, 12.0)),
        height={
            "zakkyo": 19.0,
            "tower": 120.0,
            "commercial": 36.0,
            "panel": 30.0,
            "low_roof": 11.0,
        }[style],
        floors={"zakkyo": 5, "tower": 30, "commercial": 9, "panel": 8, "low_roof": 3}[style],
        style=style,
        wall="glass_dk" if tall else "plaster",
        glass="navy" if tall else "win_dk",
        roof="gray",
        signs=("red", "blue", "yellow", "lime", "cyan"),
        roles=("street", "street", "back", "back"),
        near=near,
        drawn=True,
        roof_boxes=(),
        look=Look(mull_pitch=4.0, mull_w=0.45, spandrel_step=3, mull_color="pearl"),
    )


def facade_tris(plan: BuildingPlan) -> int:
    buf = MeshBuf()
    pts = plan.outline
    roof_z = plan.height - 0.9
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        length = hypot(b[0] - a[0], b[1] - a[1])
        e = Edge(
            buf,
            plan,
            a[0],
            a[1],
            (b[0] - a[0]) / length,
            (b[1] - a[1]) / length,
            length,
            plan.roles[i],
            random.Random(plan.seed * 131 + i),
            roof_z,
            plan.height,
        )
        if plan.style != "tower":
            if trim_applies(plan):
                trim_walls(e)
            else:
                e.rect(0.0, length, 0.0, plan.height, 0.0, plan.wall)
        FACADES[plan.style](e)
    return buf.tris()


@pytest.mark.parametrize("style", STYLES)
def test_style_facade_does_not_add_triangles(style: Style) -> None:
    assert facade_tris(style_plan(style)) <= BASELINE_FACADE_TRIS[style] * 1.02


@pytest.mark.parametrize("style", STYLES)
def test_style_facade_uses_its_own_trim_row(style: Style) -> None:
    buf = MeshBuf()
    build_building(style_plan(style), buf)
    assert buf.trim.faces
    used = set()
    for face in buf.trim.faces:
        v = buf.trim.uvs[face[0]][1]
        used.update(
            n
            for n, r in ROWS.items()
            if 1 - r.y1 / SHEET_H - 1e-9 <= v <= 1 - r.y0 / SHEET_H + 1e-9
        )
    expect = {
        "zakkyo": {"win_sash", "win_ribbon"},
        "tower": {"tw_fine", "tw_mid", "tw_wide"},
        "commercial": {"com_ribbon"},
        "panel": {"pan_win"},
        "low_roof": {"low_win"},
    }[style]
    assert used & expect


def test_glass_tint_is_stable_per_seed_and_varies_between_buildings() -> None:
    for seed in range(30):
        assert glass_tint(style_plan("panel", seed=seed)) == glass_tint(
            style_plan("panel", seed=seed)
        )
    picked = {glass_tint(style_plan("panel", seed=s)) for s in range(60)}
    assert picked == set(GLASS_TINTS)


def test_window_faces_carry_the_buildings_glass_tint() -> None:
    plan = style_plan("commercial", seed=3)
    buf = MeshBuf()
    build_building(plan, buf)
    assert glass_tint(plan) in set(buf.trim.tints)


@pytest.mark.parametrize(("pitch", "row"), [(3.0, "tw_fine"), (4.0, "tw_mid"), (6.0, "tw_wide")])
def test_curtain_row_follows_mullion_pitch(pitch: float, row: str) -> None:
    assert curtain_row(pitch) == row


def test_curtain_pieces_are_not_stretched() -> None:
    buf = MeshBuf()
    build_building(style_plan("tower"), buf)
    heights = {round(buf.trim.verts[f[2]][2] - buf.trim.verts[f[0]][2], 3) for f in buf.trim.faces}
    assert max(heights) <= CURTAIN_H + 1e-6
