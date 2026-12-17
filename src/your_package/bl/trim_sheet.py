from collections.abc import Callable
from pathlib import Path

from your_package.bl.trim_curtain_rows import paint_tw_fine, paint_tw_mid, paint_tw_wide
from your_package.bl.trim_facade_rows import paint_com_ribbon, paint_low_win, paint_pan_win
from your_package.bl.trim_pixels import RowCanvas
from your_package.bl.trim_rows import GUTTER, ROWS, SCALE, SHEET_H, SHEET_W
from your_package.bl.trim_shop_rows import paint_door, paint_glass, paint_shutter
from your_package.bl.trim_sign_bands import paint_band_a, paint_band_b
from your_package.bl.trim_sign_boards import (
    paint_board_a,
    paint_board_b,
    paint_inner_a,
    paint_inner_b,
)
from your_package.bl.trim_sign_tall import paint_tall
from your_package.bl.trim_wall_rows import paint_paint, paint_panel, paint_tile
from your_package.bl.trim_window_rows import paint_ribbon, paint_sash
from your_package.osm.raster import Canvas

PAINTERS: dict[str, Callable[[RowCanvas], None]] = {
    "wall_tile": paint_tile,
    "wall_panel": paint_panel,
    "wall_paint": paint_paint,
    "win_sash": paint_sash,
    "win_ribbon": paint_ribbon,
    "shop_glass": paint_glass,
    "shop_shutter": paint_shutter,
    "shop_door": paint_door,
    "com_ribbon": paint_com_ribbon,
    "pan_win": paint_pan_win,
    "low_win": paint_low_win,
    "tw_fine": paint_tw_fine,
    "tw_mid": paint_tw_mid,
    "tw_wide": paint_tw_wide,
    "sign_band_a": paint_band_a,
    "sign_band_b": paint_band_b,
    "sign_board_a": paint_board_a,
    "sign_board_b": paint_board_b,
    "sign_inner_a": paint_inner_a,
    "sign_inner_b": paint_inner_b,
    "sign_tall": paint_tall,
}
BACKGROUND = (255, 255, 255)
STRIDE = SHEET_W * SCALE * 3


def _extend_gutters(cv: Canvas, y0: int, y1: int) -> None:
    y0, y1 = y0 * SCALE, y1 * SCALE
    top = bytes(cv.buf[y0 * STRIDE : (y0 + 1) * STRIDE])
    bottom = bytes(cv.buf[(y1 - 1) * STRIDE : y1 * STRIDE])
    for g in range(1, GUTTER * SCALE + 1):
        cv.buf[(y0 - g) * STRIDE : (y0 - g + 1) * STRIDE] = top
        cv.buf[(y1 - 1 + g) * STRIDE : (y1 + g) * STRIDE] = bottom


def sheet_canvas() -> Canvas:
    cv = Canvas(SHEET_W * SCALE, SHEET_H * SCALE, BACKGROUND)
    for name, row in ROWS.items():
        PAINTERS[name](RowCanvas(cv, row.y0, SHEET_W, row.px_h, SCALE))
        _extend_gutters(cv, row.y0, row.y1)
    return cv


def sheet_png() -> bytes:
    return sheet_canvas().to_png()


def write_sheet(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(sheet_png())
    return path
