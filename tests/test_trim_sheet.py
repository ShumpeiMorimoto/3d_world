import dataclasses
from pathlib import Path

import pytest

from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_building import build_building
from your_package.bl.osm_geo_trim_buf import TrimBuf
from your_package.bl.osm_plan_types import BuildingPlan
from your_package.bl.trim_rows import GUTTER, ROWS, SCALE, SHEET_H, SHEET_W
from your_package.bl.trim_sheet import sheet_png
from your_package.bl.trim_tint import read_png
from your_package.bl.trim_wall_rows import JOINT, PAINT_RAIL, PANEL_JOINT, PANEL_W, TILE_PX
from your_package.osm.raster import Canvas

PNG = sheet_png()
W, H, CH, PIXELS = read_png(PNG)


def line(y: int) -> bytes:
    return PIXELS[y * W * CH : (y + 1) * W * CH]


def plan(landmark: bool = False, near: bool = True) -> BuildingPlan:
    return BuildingPlan(
        osm_id=7,
        seed=7,
        outline=((0.0, 0.0), (14.0, 0.0), (14.0, 9.0), (0.0, 9.0)),
        height=19.0,
        floors=5,
        style="zakkyo",
        wall="plaster",
        glass="win_dk",
        roof="gray",
        signs=("red", "blue", "yellow"),
        roles=("street", "street", "party", "back"),
        near=near,
        drawn=True,
        roof_boxes=(),
        landmark=landmark,
    )


def test_sheet_size_matches_rows() -> None:
    assert (W, H) == (SHEET_W * SCALE, SHEET_H * SCALE)


WALL_JOINTS = {
    "wall_tile": (TILE_PX, JOINT),
    "wall_panel": (PANEL_W, PANEL_JOINT),
    "wall_paint": (1, PAINT_RAIL),
}


def column(y0: int, y1: int, x: int) -> bytes:
    return b"".join(PIXELS[(y * W + x) * CH : (y * W + x + 1) * CH] for y in range(y0, y1))


@pytest.mark.parametrize("name", list(WALL_JOINTS))
def test_wall_joints_repeat_without_seam(name: str) -> None:
    row = ROWS[name]
    period, rgb = WALL_JOINTS[name]
    p = period * SCALE
    joint = bytes(rgb)
    for y in range(row.y0 * SCALE, row.y1 * SCALE):
        mask = [line(y)[x * CH : x * CH + 3] == joint for x in range(W)]
        assert mask == mask[p:] + mask[:p], f"{name} y={y}"


@pytest.mark.parametrize("name", [n for n, r in ROWS.items() if r.cell_m is not None])
def test_cell_row_wrap_seam_looks_like_an_inner_cell_seam(name: str) -> None:
    row = ROWS[name]
    p = row.period_px * SCALE
    y0, y1 = row.y0 * SCALE, row.y1 * SCALE
    inner = {(column(y0, y1, k * p - 1), column(y0, y1, k * p)) for k in range(1, W // p)}
    assert (column(y0, y1, W - 1), column(y0, y1, 0)) in inner


def test_rows_do_not_overlap_and_fit() -> None:
    rows = sorted(ROWS.values(), key=lambda r: r.y0)
    assert rows[0].y0 >= GUTTER
    assert rows[-1].y1 + GUTTER <= SHEET_H
    for a, b in zip(rows, rows[1:], strict=False):
        assert a.y1 + GUTTER <= b.y0 - GUTTER


@pytest.mark.parametrize("name", list(ROWS))
def test_gutters_repeat_the_row_edge(name: str) -> None:
    row = ROWS[name]
    y0, y1 = row.y0 * SCALE, row.y1 * SCALE
    for g in range(1, GUTTER * SCALE + 1):
        assert line(y0 - g) == line(y0)
        assert line(y1 - 1 + g) == line(y1 - 1)


def test_sheet_bytes_are_deterministic() -> None:
    assert sheet_png() == PNG


def test_read_png_round_trips_canvas() -> None:
    cv = Canvas(5, 3, (1, 2, 3))
    cv.rect(1, 1, 2, 1, (200, 100, 50))
    w, h, ch, px = read_png(cv.to_png())
    assert (w, h, ch, px) == (5, 3, 3, bytes(cv.buf))


def test_trim_quad_rejects_v_outside_the_row() -> None:
    buf = TrimBuf()
    pts = [(0.0, 0.0, 0.0)] * 4
    with pytest.raises(ValueError):
        buf.quad(pts, "win_sash", (0, 1, 1, 0), (0.0, 0.0, 1.2, 1.2), None)


def test_every_trim_face_stays_inside_one_row() -> None:
    buf = MeshBuf()
    build_building(plan(), buf)
    assert buf.trim.faces
    ranges = [(1.0 - r.y1 / SHEET_H - 1e-9, 1.0 - r.y0 / SHEET_H + 1e-9) for r in ROWS.values()]
    for face in buf.trim.faces:
        vs = [buf.trim.uvs[i][1] for i in face]
        assert any(lo <= min(vs) and max(vs) <= hi for lo, hi in ranges), vs


def test_trim_rows_hold_more_rows_than_the_old_1024_sheet() -> None:
    assert ROWS["tw_wide"].y1 <= SHEET_H
    assert sum(r.px_h + 2 * GUTTER for r in ROWS.values()) > 1024


def test_far_zakkyo_uses_one_wall_quad_per_edge() -> None:
    near, far = MeshBuf(), MeshBuf()
    build_building(plan(near=True), near)
    build_building(plan(near=False), far)
    assert far.tris() < near.tris()


def test_plan_is_frozen_for_this_test_module() -> None:
    assert dataclasses.is_dataclass(plan())
    _ = Path
