from your_package.bl.trim_pixels import RowCanvas
from your_package.osm.raster import Color

FRAME: Color = (228, 230, 232)
FRAME_DK: Color = (176, 180, 186)
GLASS: Color = (58, 82, 102)
GLASS_HI: Color = (84, 112, 134)
BLIND: Color = (216, 210, 192)
BLIND_GAP: Color = (140, 138, 128)
LIT: Color = (238, 216, 150)
LIT_DK: Color = (206, 178, 112)
CURTAIN: Color = (196, 174, 146)
CURTAIN_FOLD: Color = (166, 146, 120)
SILL: Color = (214, 216, 218)
SILL_SHADOW: Color = (118, 124, 132)

SIDE = 8
TOP = 10
SILL_H = 16
SHADOW_H = 4
BAR = 8

SASH_CELLS = ("plain", "blinds", "plain", "curtain")
RIBBON_CELLS = ("plain", "plain", "blinds", "plain", "lit", "plain", "curtain", "plain")


def pane(rc: RowCanvas, x: int, y: int, w: int, h: int, kind: str) -> None:
    if kind == "lit":
        rc.rect(x, y, w, h, LIT)
        rc.rect(x, y, w, 6, LIT_DK)
        return
    rc.rect(x, y, w, h, GLASS)
    if kind == "blinds":
        for yy in range(y, y + int(h * 0.62), 9):
            rc.rect(x, yy, w, 6, BLIND)
            rc.rect(x, yy + 6, w, 3, BLIND_GAP)
    elif kind == "curtain":
        cw = int(w * 0.45)
        rc.rect(x, y, cw, h, CURTAIN)
        for fx in range(x + 8, x + cw, 14):
            rc.rect(fx, y, 3, h, CURTAIN_FOLD)
    elif w >= 40:
        rc.poly(
            [(x + 8, y + h), (x + 20, y + h), (x + 20 + h * 0.4, y), (x + 8 + h * 0.4, y)], GLASS_HI
        )
        rc.rect(x, y, w, 3, GLASS_HI)


def _sill(rc: RowCanvas, x: int, w: int) -> None:
    rc.rect(x, rc.h - SILL_H - SHADOW_H, w, SILL_H, SILL)
    rc.rect(x, rc.h - SHADOW_H, w, SHADOW_H, SILL_SHADOW)


def _sash_cell(rc: RowCanvas, x0: int, pw: int, kind: str) -> None:
    rc.rect(x0, 0, pw, rc.h, FRAME)
    gy1 = rc.h - SILL_H - SHADOW_H - BAR
    gx0, gx1 = x0 + SIDE, x0 + pw - SIDE
    mid = x0 + pw // 2
    transom = TOP + (gy1 - TOP) * 3 // 10
    left = (gx0, mid - BAR // 2)
    right = (mid + BAR // 2, gx1)
    for xa, xb in (left, right):
        pane(rc, xa, TOP, xb - xa, transom - TOP, "plain" if kind != "lit" else "lit")
        pane(rc, xa, transom + BAR, xb - xa, gy1 - transom - BAR, kind)
    rc.rect(gx0, gy1, gx1 - gx0, BAR, FRAME_DK)
    rc.rect(x0, 0, 1, rc.h - SHADOW_H, FRAME_DK)
    rc.rect(x0 + pw - 1, 0, 1, rc.h - SHADOW_H, FRAME_DK)
    _sill(rc, x0, pw)


def paint_sash(rc: RowCanvas) -> None:
    pw = 256
    for k in range(rc.w // pw):
        _sash_cell(rc, k * pw, pw, SASH_CELLS[k % len(SASH_CELLS)])


def paint_ribbon(rc: RowCanvas) -> None:
    pw = 128
    rc.rect(0, 0, rc.w, rc.h, FRAME)
    gy1 = rc.h - SILL_H - SHADOW_H - 4
    top = 10
    for k in range(rc.w // pw):
        x0 = k * pw
        pane(rc, x0 + 4, top, pw - 8, gy1 - top, RIBBON_CELLS[k % len(RIBBON_CELLS)])
        rc.rect(x0, 0, 1, rc.h - SHADOW_H, FRAME_DK)
    rc.rect(0, gy1, rc.w, 4, FRAME_DK)
    _sill(rc, 0, rc.w)
