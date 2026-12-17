from your_package.bl.trim_pixels import RowCanvas
from your_package.bl.trim_window_rows import (
    FRAME,
    FRAME_DK,
    SILL,
    SILL_SHADOW,
    pane,
)
from your_package.osm.raster import Color

SPANDREL: Color = (196, 200, 206)
SPANDREL_LINE: Color = (150, 156, 164)
BELT: Color = (240, 238, 232)
BELT_SHADOW: Color = (150, 148, 142)
PANEL_FACE: Color = (238, 238, 236)
PANEL_EDGE: Color = (150, 150, 148)
PANEL_LINTEL: Color = (176, 178, 182)
SMALL_FACE: Color = (232, 230, 224)
SMALL_EDGE: Color = (160, 158, 150)
SHUTTER: Color = (120, 128, 138)
SHUTTER_LINE: Color = (96, 104, 114)

RIBBON_CELL = 256
RIBBON_KINDS = ("plain", "plain", "blinds", "plain")
PANEL_CELL = 256
PANEL_KINDS = ("plain", "blinds", "plain", "plain")
SMALL_CELL = 256
SMALL_KINDS = ("plain", "curtain", "plain", "blinds")


def _ribbon_cell(rc: RowCanvas, x0: int, kind: str) -> None:
    pier = 10
    win_h = 74
    rc.rect(x0, 0, RIBBON_CELL, rc.h, FRAME)
    pw = RIBBON_CELL - 2 * pier
    half = (pw - 6) // 2
    for xa in (x0 + pier, x0 + pier + half + 6):
        pane(rc, xa, 4, half, win_h - 4, kind)
    rc.rect(x0 + pier + half, 4, 6, win_h, FRAME_DK)
    rc.rect(x0 + pier, win_h, pw, 4, FRAME_DK)
    rc.rect(x0, win_h + 4, RIBBON_CELL, 30, SPANDREL)
    rc.rect(x0, win_h + 4, RIBBON_CELL, 2, SPANDREL_LINE)
    rc.rect(x0, 110, RIBBON_CELL, rc.h - 110, BELT)
    rc.rect(x0, 110, RIBBON_CELL, 2, BELT_SHADOW)
    rc.rect(x0, 0, 1, rc.h, FRAME_DK)


def paint_com_ribbon(rc: RowCanvas) -> None:
    for k in range(rc.w // RIBBON_CELL):
        _ribbon_cell(rc, k * RIBBON_CELL, RIBBON_KINDS[k % len(RIBBON_KINDS)])


def _panel_cell(rc: RowCanvas, x0: int, kind: str) -> None:
    rc.rect(x0, 0, PANEL_CELL, rc.h, PANEL_FACE)
    rc.rect(x0, 0, 2, rc.h, PANEL_EDGE)
    win_w = 104
    wx = x0 + (PANEL_CELL - win_w) // 2
    top, bottom = 18, rc.h - 22
    rc.rect(wx - 6, top - 6, win_w + 12, bottom - top + 12, FRAME_DK)
    pane(rc, wx, top, win_w, bottom - top, kind)
    rc.rect(wx - 8, bottom + 6, win_w + 16, 6, SILL)
    rc.rect(wx - 8, bottom + 12, win_w + 16, 3, SILL_SHADOW)
    rc.rect(x0, 0, PANEL_CELL, 3, PANEL_LINTEL)
    rc.rect(x0, rc.h - 3, PANEL_CELL, 3, PANEL_LINTEL)


def paint_pan_win(rc: RowCanvas) -> None:
    for k in range(rc.w // PANEL_CELL):
        _panel_cell(rc, k * PANEL_CELL, PANEL_KINDS[k % len(PANEL_KINDS)])


def _small_cell(rc: RowCanvas, x0: int, kind: str) -> None:
    rc.rect(x0, 0, SMALL_CELL, rc.h, SMALL_FACE)
    rc.rect(x0, 0, 1, rc.h, SMALL_EDGE)
    win_w = 112
    wx = x0 + (SMALL_CELL - win_w) // 2
    top, bottom = 14, rc.h - 28
    rc.rect(wx - 5, top - 5, win_w + 10, bottom - top + 10, FRAME_DK)
    pane(rc, wx, top, win_w, bottom - top, kind)
    rc.rect(wx + win_w // 2 - 2, top, 4, bottom - top, FRAME_DK)
    rc.rect(wx - 9, bottom + 5, win_w + 18, 8, SILL)
    rc.rect(wx - 9, bottom + 13, win_w + 18, 4, SILL_SHADOW)


def paint_low_win(rc: RowCanvas) -> None:
    for k in range(rc.w // SMALL_CELL):
        _small_cell(rc, k * SMALL_CELL, SMALL_KINDS[k % len(SMALL_KINDS)])
