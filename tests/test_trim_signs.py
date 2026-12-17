import random
from dataclasses import replace

import pytest

from tests.test_trim_styles import BASELINE_FACADE_TRIS, facade_tris, style_plan
from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_building import build_building
from your_package.bl.osm_geo_trim_sign import band_groups, cells_in, pick_run, tex_range
from your_package.bl.osm_plan_types import Style
from your_package.bl.trim_rows import (
    ROWS,
    SHEET_H,
    SIGN_BAND_ROWS,
    SIGN_BOARD_ROWS,
    SIGN_INNER_ROWS,
    SIGN_TALL_ROW,
)
from your_package.bl.trim_sheet import sheet_png
from your_package.bl.trim_sign_bands import DESIGNS as BANDS
from your_package.bl.trim_sign_boards import BOARDS, INNERS
from your_package.bl.trim_sign_tall import DESIGNS as TALLS
from your_package.bl.trim_tint import read_png

SIGN_ROW_NAMES = (*SIGN_BAND_ROWS, *SIGN_BOARD_ROWS, *SIGN_INNER_ROWS, SIGN_TALL_ROW)


def row_of(v: float) -> str | None:
    for name in SIGN_ROW_NAMES:
        r = ROWS[name]
        if 1 - r.y1 / SHEET_H - 1e-9 <= v <= 1 - r.y0 / SHEET_H + 1e-9:
            return name
    return None


def sign_faces(buf: MeshBuf) -> list[tuple[str, float, float, int]]:
    out = []
    for face in buf.trim.faces:
        row = row_of(buf.trim.uvs[face[0]][1])
        if row is None:
            continue
        us = [buf.trim.uvs[i][0] for i in face]
        out.append((row, min(us), max(us), len(face)))
    return out


def cells_of(row: str, u0: float, u1: float) -> list[int]:
    r = ROWS[row]
    cell = (r.cell_m or 1.0) / r.span_m
    first = round(u0 / cell)
    return list(range(first, first + round((u1 - u0) / cell)))


def quad_size(buf: MeshBuf, face: tuple[int, ...]) -> tuple[float, float]:
    xs = [buf.trim.verts[i] for i in face]
    width = max(abs(p[0] - xs[0][0]) + abs(p[1] - xs[0][1]) for p in xs)
    return width, max(p[2] for p in xs) - min(p[2] for p in xs)


def test_design_counts_meet_the_minimums_and_fit_the_rows() -> None:
    assert len(BANDS) >= 12 and len(BOARDS) >= 6 and len(INNERS) >= 6 and len(TALLS) >= 6
    capacity = {
        "band": 2 * cells_in("sign_band_a"),
        "board": 2 * cells_in("sign_board_a"),
        "inner": 2 * cells_in("sign_inner_a"),
        "tall": cells_in("sign_tall"),
    }
    assert len(BANDS) <= capacity["band"] and len(BOARDS) <= capacity["board"]
    assert len(INNERS) <= capacity["inner"] and len(TALLS) <= capacity["tall"]


def test_sign_rows_fit_inside_the_sheet_without_overlap() -> None:
    spans = sorted((ROWS[n].y0, ROWS[n].y1) for n in SIGN_ROW_NAMES)
    assert spans[-1][1] <= SHEET_H
    for a, b in zip(spans, spans[1:], strict=False):
        assert a[1] < b[0]


def test_sign_cells_keep_plain_ground_at_both_edges() -> None:
    w, _, ch, px = read_png(sheet_png())
    for name in SIGN_ROW_NAMES:
        r = ROWS[name]
        period = r.period_px * 2
        for y in range(r.y0 * 2, r.y1 * 2, 7):
            for k in range(w // period):
                for x in (k * period, k * period + period - 1):
                    i = (y * w + x) * ch
                    assert px[i : i + 3] == b"\xff\xff\xff", (name, k, y)


def test_same_seed_picks_the_same_signs() -> None:
    def build(seed: int) -> list[tuple[str, float, float, int]]:
        buf = MeshBuf()
        build_building(style_plan("commercial", seed=seed), buf)
        return sign_faces(buf)

    assert build(5) == build(5)
    assert len({tuple(build(s)) for s in range(12)}) > 6


@pytest.mark.parametrize("seed", range(10))
def test_neighbouring_shop_signs_never_repeat_a_design(seed: int) -> None:
    rng = random.Random(seed)
    for length in (7.0, 12.0, 20.0, 31.0):
        groups = band_groups(length, True, rng)
        used: set[tuple[str, int]] = set()
        previous: set[tuple[str, int]] = set()
        for g in groups:
            row, start = pick_run(rng, SIGN_BAND_ROWS, g, used, previous)
            now = {(row, (start + k) % 8) for k in range(g)}
            assert not now & previous
            previous = now


def test_band_pieces_are_whole_cells_with_little_stretch() -> None:
    rng = random.Random(3)
    for length in (4.0, 5.5, 9.0, 16.0, 27.0):
        for near in (True, False):
            groups = band_groups(length, near, rng)
            stretch = length / (sum(groups) * 2.0)
            assert 0.75 <= stretch <= 1.25, (length, stretch)


@pytest.mark.parametrize("style", ["zakkyo", "commercial"])
def test_sign_uvs_stay_on_whole_cells_of_their_row(style: Style) -> None:
    for seed in range(8):
        buf = MeshBuf()
        build_building(style_plan(style, seed=seed), buf)
        faces = sign_faces(buf)
        assert faces
        for row, u0, u1, nverts in faces:
            assert nverts == 4
            r = ROWS[row]
            cell = (r.cell_m or 1.0) / r.span_m
            assert u0 >= -1e-9
            assert u1 <= 1.0 + 1e-9 or row in SIGN_BAND_ROWS
            assert abs(u0 / cell - round(u0 / cell)) < 1e-6
            assert abs((u1 - u0) / cell - round((u1 - u0) / cell)) < 1e-6
            assert all(
                c < round(r.span_m / (r.cell_m or 1.0)) or row in SIGN_BAND_ROWS
                for c in cells_of(row, u0, u1)
            )


@pytest.mark.parametrize(("height", "floors"), [(36.0, 9), (16.0, 4), (9.0, 3)])
def test_commercial_wall_sign_keeps_the_board_aspect(height: float, floors: int) -> None:
    buf = MeshBuf()
    build_building(replace(style_plan("commercial"), height=height, floors=floors), buf)
    boards = [f for f in buf.trim.faces if row_of(buf.trim.uvs[f[0]][1]) in SIGN_BOARD_ROWS]
    assert boards
    for board in boards:
        assert quad_size(buf, board)[0] / quad_size(buf, board)[1] == pytest.approx(2.0, rel=1e-6)


def test_tall_sign_keeps_the_column_aspect() -> None:
    buf = MeshBuf()
    build_building(style_plan("zakkyo"), buf)
    talls = [f for f in buf.trim.faces if row_of(buf.trim.uvs[f[0]][1]) == SIGN_TALL_ROW]
    assert talls
    for tall in talls:
        assert quad_size(buf, tall)[1] / quad_size(buf, tall)[0] == pytest.approx(4.0, rel=1e-6)


def test_tex_range_spans_whole_cells() -> None:
    assert tex_range("sign_band_a", 3, 2) == (6.0, 10.0)


@pytest.mark.parametrize("style", ["zakkyo", "commercial"])
def test_signs_add_at_most_one_percent_triangles(style: Style) -> None:
    assert facade_tris(style_plan(style)) <= BASELINE_FACADE_TRIS[style] * 1.01
