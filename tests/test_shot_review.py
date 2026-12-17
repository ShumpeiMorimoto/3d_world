import struct
import zlib
from pathlib import Path

import pytest

from your_package.shot_review import verdict
from your_package.shot_review.cli import run_review
from your_package.shot_review.flat_metrics import flat_fraction
from your_package.shot_review.grid import Grid, box_shrink
from your_package.shot_review.png_io import SIGNATURE, _chunk, read_grid, read_rgb, write_rgb
from your_package.shot_review.verdict import review_grid


def solid(w: int, h: int, rgb: tuple[int, int, int]) -> Grid:
    return Grid(w, h, bytes(rgb) * (w * h))


def pattern(w: int, h: int, f) -> Grid:
    return Grid(w, h, b"".join(bytes(f(x, y)) for y in range(h) for x in range(w)))


def test_uniform_gray_is_haze() -> None:
    for v in (90, 150, 230):
        assert review_grid(solid(40, 24, (v, v, v))).defects == ("haze",)


def test_half_flat_image_measures_half(monkeypatch: pytest.MonkeyPatch) -> None:
    g = pattern(
        40,
        24,
        lambda x, y: (40, 120, 60) if x < 20 else ((x * 6) % 256, (y * 10) % 256, (x * y) % 256),
    )
    assert flat_fraction(g) == pytest.approx(0.5, abs=0.02)
    monkeypatch.setitem(verdict.THRESHOLDS, "flat_fraction_max", 0.3)
    assert "flat" in review_grid(g).defects


def test_checkerboard_has_no_defect() -> None:
    g = pattern(40, 24, lambda x, y: (30, 60, 200) if (x + y) % 2 else (220, 200, 40))
    assert review_grid(g).defects == ()


def test_png_roundtrip(tmp_path: Path) -> None:
    g = pattern(7, 5, lambda x, y: (x * 30, y * 40, (x * y) % 256))
    f = tmp_path / "a.png"
    write_rgb(f, g.width, g.height, g.rgb)
    assert read_rgb(f) == (7, 5, g.rgb)


def test_rgba_with_sub_filter_drops_alpha(tmp_path: Path) -> None:
    row = [(10, 20, 30, 255), (14, 25, 40, 128)]
    flat_px = bytes(v for p in row for v in p)
    sub = bytes(
        [flat_px[0], flat_px[1], flat_px[2], flat_px[3]]
        + [(flat_px[i] - flat_px[i - 4]) & 255 for i in range(4, 8)]
    )
    raw = b"\x01" + sub
    ihdr = struct.pack(">IIBBBBB", 2, 1, 8, 6, 0, 0, 0)
    f = tmp_path / "rgba.png"
    f.write_bytes(
        SIGNATURE
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(raw))
        + _chunk(b"IEND", b"")
    )
    assert read_rgb(f) == (2, 1, bytes([10, 20, 30, 14, 25, 40]))


def test_box_shrink_averages() -> None:
    g = box_shrink(4, 2, bytes([0] * 12 + [100] * 12), 2)
    assert (g.width, g.height) == (2, 1)
    assert g.rgb == bytes([50] * 6)


def test_unsupported_png_is_rejected(tmp_path: Path) -> None:
    f = tmp_path / "gray.png"
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    f.write_bytes(
        SIGNATURE
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(b"\x00\x00"))
        + _chunk(b"IEND", b"")
    )
    with pytest.raises(ValueError):
        read_grid(f)


def test_cli_exit_code(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ok = pattern(40, 24, lambda x, y: (30, 60, 200) if (x + y) % 2 else (220, 200, 40))
    write_rgb(tmp_path / "ok.png", ok.width, ok.height, ok.rgb)
    assert run_review([str(tmp_path)]) == 0
    write_rgb(tmp_path / "gray.png", 40, 24, bytes([128]) * (40 * 24 * 3))
    assert run_review([str(tmp_path)]) == 1
    assert "haze" in capsys.readouterr().out
