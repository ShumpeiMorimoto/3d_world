import math
from collections.abc import Callable
from pathlib import Path

import pytest

from your_package.osm.areas import get_area
from your_package.osm.elev_build import Mosaic
from your_package.osm.elev_fetch import fetch_tiles, tile_path
from your_package.osm.elev_field import HeightField
from your_package.osm.elev_poly import chain, inside, resample
from your_package.osm.elev_profile import profile
from your_package.osm.elev_smooth import fill_holes, gradients, median_filter, smooth
from your_package.osm.elev_tiles import (
    TILE_PX,
    TileKey,
    geo_of_px,
    global_px,
    parse_tile_text,
    tile_url,
    tiles_covering,
)
from your_package.osm.project import Projector


def tile_text(
    fn: Callable[[int, int], float] | None = None, special: dict[tuple[int, int], str] | None = None
) -> str:
    rows = []
    for r in range(TILE_PX):
        cells = []
        for c in range(TILE_PX):
            if special and (c, r) in special:
                cells.append(special[(c, r)])
            elif fn is not None:
                cells.append(f"{fn(c, r):.2f}")
            else:
                cells.append("10.00")
        rows.append(",".join(cells))
    return "\n".join(rows) + "\n"


def plane_field(n: int = 5, step: float = 5.0) -> HeightField:
    vals = tuple(2.0 * (i * step) + 3.0 * (j * step) for j in range(n) for i in range(n))
    return HeightField(0.0, 0.0, step, n, n, vals)


def test_tile_numbers_for_scramble_crossing() -> None:
    gx, gy = global_px(35.6595, 139.7005)
    assert (int(gx // TILE_PX), int(gy // TILE_PX)) == (29099, 12905)
    lat, lon = geo_of_px(gx, gy)
    assert lat == pytest.approx(35.6595, abs=1e-9)
    assert lon == pytest.approx(139.7005, abs=1e-9)


def test_shibuya_needs_four_tiles_with_margin() -> None:
    keys = tiles_covering(get_area("shibuya"), 50.0)
    assert sorted((k.x, k.y) for k in keys) == [
        (29099, 12905),
        (29099, 12906),
        (29100, 12905),
        (29100, 12906),
    ]
    assert tile_url(keys[0]).endswith("/xyz/dem5a/15/29099/12905.txt")


def test_zero_margin_never_needs_more_tiles_than_margin() -> None:
    area = get_area("shibuya")
    assert len(tiles_covering(area, 0.0)) <= len(tiles_covering(area, 50.0))


def test_parse_reads_values_and_marks_missing() -> None:
    vals = parse_tile_text(tile_text(special={(0, 0): "e", (1, 0): "-1.50", (255, 255): "36.33"}))
    assert len(vals) == TILE_PX * TILE_PX
    assert math.isnan(vals[0])
    assert vals[1] == -1.5
    assert vals[-1] == 36.33
    assert vals[2] == 10.0


def test_parse_row_major_north_first() -> None:
    vals = parse_tile_text(tile_text(lambda c, r: c + 100 * r / 100))
    assert vals[TILE_PX * 3 + 7] == 7 + 3


@pytest.mark.parametrize(
    "bad",
    ["10.00\n", "<html>nope</html>", "x"],
)
def test_parse_rejects_wrong_shape(bad: str) -> None:
    with pytest.raises(ValueError):
        parse_tile_text(bad)


@pytest.mark.parametrize("cell", ["5000.00", "-500.00"])
def test_parse_rejects_values_outside_plausible_range(cell: str) -> None:
    with pytest.raises(ValueError):
        parse_tile_text(tile_text(special={(9, 9): cell}))


def test_parse_rejects_unexpected_token_and_implausible_value() -> None:
    with pytest.raises(ValueError):
        parse_tile_text(tile_text(special={(3, 4): "abc"}))
    with pytest.raises(ValueError):
        parse_tile_text(tile_text(special={(3, 4): "99999.00"}))
    with pytest.raises(ValueError):
        parse_tile_text(tile_text(special={(3, 4): "nan"}))


def test_mosaic_bilinear_on_pixel_centres() -> None:
    key = TileKey(29099, 12905)
    mos = Mosaic({key: parse_tile_text(tile_text(lambda c, r: 0.5 * c + 2.0 * r))})
    gx = key.x * TILE_PX + 100.75
    gy = key.y * TILE_PX + 60.25
    lat, lon = geo_of_px(gx, gy)
    assert mos.at_geo(lat, lon) == pytest.approx(0.5 * 100.25 + 2.0 * 59.75, abs=0.02)


def test_mosaic_crosses_tile_border_and_flags_missing() -> None:
    a, b = TileKey(29099, 12905), TileKey(29100, 12905)
    f = parse_tile_text(tile_text(lambda c, r: c * 0.01))
    g = parse_tile_text(tile_text(lambda c, r: 2.56 + c * 0.01))
    mos = Mosaic({a: f, b: g})
    lat, lon = geo_of_px(b.x * TILE_PX + 0.0, a.y * TILE_PX + 50.5)
    assert mos.at_geo(lat, lon) == pytest.approx(2.555, abs=0.005)
    lat, lon = geo_of_px(a.x * TILE_PX + 30.5, (a.y + 1) * TILE_PX + 5.5)
    assert math.isnan(mos.at_geo(lat, lon))


def test_mosaic_nan_corner_gives_nan() -> None:
    key = TileKey(29099, 12905)
    mos = Mosaic({key: parse_tile_text(tile_text(special={(50, 50): "e"}))})
    lat, lon = geo_of_px(key.x * TILE_PX + 50.7, key.y * TILE_PX + 50.7)
    assert math.isnan(mos.at_geo(lat, lon))
    lat, lon = geo_of_px(key.x * TILE_PX + 80.5, key.y * TILE_PX + 80.5)
    assert mos.at_geo(lat, lon) == 10.0


def test_fill_holes_uses_neighbours_and_keeps_known() -> None:
    n = 5
    vals = [float(i) for j in range(n) for i in range(n)]
    for k in (12, 24):
        vals[k] = math.nan
    out = fill_holes(vals, n, n)
    assert not any(math.isnan(v) for v in out)
    assert out[12] == pytest.approx(2.0)
    assert out[0] == 0.0 and out[24] == pytest.approx(10 / 3)


def test_fill_holes_propagates_through_large_gap_and_rejects_empty() -> None:
    n = 7
    vals = [math.nan] * (n * n)
    vals[0] = 8.0
    assert fill_holes(vals, n, n) == [8.0] * (n * n)
    with pytest.raises(ValueError):
        fill_holes([math.nan] * 9, 3, 3)


def test_field_bilinear_is_exact_on_a_plane() -> None:
    f = plane_field()
    for x, y in [(0.0, 0.0), (7.5, 3.2), (20.0, 20.0), (12.3, 19.9)]:
        assert f.at(x, y) == pytest.approx(2 * x + 3 * y)
    assert f.at(5.0, 10.0) == f.node(1, 2)


def test_field_outside_clamps_to_edge_value() -> None:
    f = plane_field()
    assert f.contains(10.0, 10.0) and not f.contains(-0.1, 0.0)
    assert f.at(-100.0, 10.0) == f.at(0.0, 10.0)
    assert f.at(500.0, 500.0) == f.at(20.0, 20.0)


def test_field_rejects_bad_shape_and_nan() -> None:
    with pytest.raises(ValueError):
        HeightField(0, 0, 5.0, 3, 3, (1.0,) * 8)
    with pytest.raises(ValueError):
        HeightField(0, 0, 5.0, 2, 2, (1.0, math.nan, 1.0, 1.0))


def test_field_save_load_roundtrip(tmp_path: Path) -> None:
    f = plane_field()
    path = tmp_path / "sub" / "h.json"
    f.save(path, {"source": "t", "step": 5.0})
    g, meta = HeightField.load(path)
    assert meta == {"source": "t", "step": 5.0}
    assert g.at(7.5, 3.2) == pytest.approx(f.at(7.5, 3.2))
    assert b"\r" not in path.read_bytes()


def test_median_removes_spike_and_smooth_keeps_plane() -> None:
    n = 9
    vals = [10.0] * (n * n)
    vals[40] = 90.0
    assert median_filter(vals, n, n, 1)[40] == 10.0
    plane = [float(i) for j in range(n) for i in range(n)]
    out = smooth(plane, n, n, 1, 1, 1)
    assert out[4 * n + 4] == pytest.approx(4.0)


def test_gradients_of_plane() -> None:
    n = 6
    vals = [0.1 * 5.0 * i for j in range(n) for i in range(n)]
    g = gradients(vals, n, n, 5.0)
    assert all(v == pytest.approx(0.1) for v in g)


def test_projector_to_geo_inverts_to_local() -> None:
    proj = Projector(get_area("shibuya"))
    lat, lon = proj.to_geo(123.0, -45.0)
    x, y = proj.to_local(lat, lon)
    assert (x, y) == (pytest.approx(123.0), pytest.approx(-45.0))


def test_resample_and_profile_on_slope() -> None:
    pts = resample([(0.0, 0.0), (0.0, 100.0)], 5.0)
    assert len(pts) == 21 and pts[-1] == (0.0, 100.0)
    f = HeightField(
        -10.0, -10.0, 5.0, 40, 40, tuple(0.1 * (-10 + j * 5) for j in range(40) for _ in range(40))
    )
    p = profile([(0.0, 0.0), (0.0, 100.0)], f)
    assert p.z_end - p.z_start == pytest.approx(10.0)
    assert p.mean_slope == pytest.approx(0.1)
    assert p.max_slope == pytest.approx(0.1)
    down = profile([(0.0, 100.0), (0.0, 0.0)], f)
    assert down.mean_slope == pytest.approx(-0.1)
    assert down.max_slope == pytest.approx(0.1)


def test_chain_joins_ways_and_inside_polygon() -> None:
    line = chain(
        [[(10.0, 0.0), (20.0, 0.0)], [(0.0, 0.0), (10.5, 0.0)], [(50.0, 50.0), (60.0, 50.0)]]
    )
    assert line[0] == (0.0, 0.0) and line[-1] == (20.0, 0.0)
    ring = ((0.0, 0.0), (4.0, 0.0), (4.0, 4.0), (0.0, 4.0))
    assert inside((2.0, 2.0), ring) and not inside((5.0, 2.0), ring)


def test_fetch_uses_cache_without_network(tmp_path: Path) -> None:
    area = get_area("shibuya")
    for key in tiles_covering(area, 50.0):
        path = tile_path(tmp_path, area, key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(tile_text(lambda c, r: 12.0), encoding="ascii", newline="\n")
    tiles = fetch_tiles(tmp_path, area, force=False)
    assert len(tiles) == 4 and all(v[0] == 12.0 for v in tiles.values())


def test_fetch_without_cache_must_try_network(tmp_path: Path) -> None:
    with pytest.raises(Exception):  # noqa: B017
        fetch_tiles(tmp_path, get_area("shibuya"), force=False)
