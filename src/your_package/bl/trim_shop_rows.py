from your_package.bl.trim_pixels import RowCanvas
from your_package.osm.raster import Color

KICK: Color = (58, 62, 68)
KICK_LIP: Color = (96, 100, 108)
FRAME: Color = (82, 88, 96)
FRAME_HI: Color = (122, 128, 136)
GLASS: Color = (72, 102, 122)
GLASS_HI: Color = (100, 132, 150)
HANDLE: Color = (206, 196, 124)
SHELF_BG: Color = (236, 214, 150)
SHELF_LINE: Color = (170, 140, 90)
GOODS: tuple[Color, ...] = (
    (196, 64, 56),
    (58, 104, 168),
    (232, 186, 52),
    (72, 150, 96),
    (210, 110, 40),
)
POSTER: Color = (214, 70, 62)
POSTER_IN: Color = (244, 232, 214)
SHUTTERS: tuple[tuple[Color, Color], ...] = (
    ((158, 166, 170), (120, 128, 134)),
    ((126, 138, 152), (92, 102, 116)),
    ((176, 168, 146), (136, 128, 108)),
    ((148, 160, 150), (108, 120, 110)),
)
SHUTTER_BOX: Color = (84, 90, 98)
SHUTTER_RAIL: Color = (64, 68, 76)
DOOR: Color = (46, 72, 108)
DOOR_DK: Color = (30, 50, 80)
AWNING: tuple[Color, Color] = ((200, 60, 54), (240, 232, 214))
KICK_H = 32
LINTEL = 10
PW = 256
SIDE = 5

GLASS_CELLS = ("glass", "display", "glass", "poster")
DOOR_CELLS = ("door_r", "window", "door_l", "door_r")


def _kick(rc: RowCanvas, x: int, w: int) -> None:
    rc.rect(x, rc.h - KICK_H, w, KICK_H, KICK)
    rc.rect(x, rc.h - KICK_H, w, 3, KICK_LIP)


def _glass(rc: RowCanvas, x: int, w: int, kind: str) -> None:
    top, bottom = LINTEL, rc.h - KICK_H
    if kind == "display":
        rc.rect(x, top, w, bottom - top, SHELF_BG)
        for i, sy in enumerate((top + 38, top + 76)):
            rc.rect(x, sy, w, 3, SHELF_LINE)
            for j, gx in enumerate(range(x + 6, x + w - 20, 26)):
                gh = 14 + (i * 3 + j * 5) % 12
                rc.rect(gx, sy - gh, 18, gh, GOODS[(i + j) % len(GOODS)])
        return
    rc.rect(x, top, w, bottom - top, GLASS)
    if kind == "poster":
        rc.rect(x + 14, top + 14, 56, 70, POSTER)
        rc.rect(x + 20, top + 20, 44, 58, POSTER_IN)
        rc.rect(x + 28, top + 30, 28, 30, POSTER)
        return
    rc.poly([(x + 10, bottom), (x + 24, bottom), (x + 24 + 60, top), (x + 10 + 60, top)], GLASS_HI)


def _glass_cell(rc: RowCanvas, x0: int, kind: str) -> None:
    rc.rect(x0, 0, PW, rc.h, FRAME)
    inner = x0 + SIDE
    stile = x0 + PW // 2
    _glass(rc, inner, stile - 4 - inner, kind)
    _glass(rc, stile + 4, x0 + PW - SIDE - stile - 4, "glass" if kind != "display" else kind)
    rc.rect(stile - 4, LINTEL, 8, rc.h - KICK_H - LINTEL, FRAME_HI)
    rc.rect(stile - 14, 62, 4, 22, HANDLE)
    rc.rect(stile + 10, 62, 4, 22, HANDLE)
    _kick(rc, x0 + SIDE, PW - 2 * SIDE)


def paint_glass(rc: RowCanvas) -> None:
    for k in range(rc.w // PW):
        _glass_cell(rc, k * PW, GLASS_CELLS[k % len(GLASS_CELLS)])


def _door(rc: RowCanvas, x: int, w: int) -> None:
    rc.rect(x, LINTEL, w, rc.h - LINTEL, FRAME_HI)
    rc.rect(x + 5, LINTEL + 5, w - 10, rc.h - LINTEL - 5, DOOR)
    rc.rect(x + 14, LINTEL + 16, w - 28, 54, GLASS)
    rc.rect(x + 14, LINTEL + 90, w - 28, 3, DOOR_DK)
    rc.rect(x + w - 16, 84, 4, 24, HANDLE)


def _door_cell(rc: RowCanvas, x0: int, kind: str) -> None:
    rc.rect(x0, 0, PW, rc.h, FRAME)
    door_w = 70
    if kind == "window":
        _glass(rc, x0 + SIDE, PW - 2 * SIDE, "display")
        _kick(rc, x0 + SIDE, PW - 2 * SIDE)
    else:
        left = kind == "door_l"
        dx = x0 + SIDE if left else x0 + PW - SIDE - door_w
        wx = x0 + SIDE + door_w + 6 if left else x0 + SIDE
        ww = PW - 2 * SIDE - door_w - 6
        _glass(rc, wx, ww, "glass")
        _kick(rc, wx, ww)
        _door(rc, dx, door_w)
    awning_h = 22
    for i, ax in enumerate(range(x0, x0 + PW, 32)):
        rc.rect(ax, 0, 32, awning_h, AWNING[i % 2])
    rc.rect(x0, awning_h, PW, 3, SHUTTER_RAIL)


def paint_door(rc: RowCanvas) -> None:
    for k in range(rc.w // PW):
        _door_cell(rc, k * PW, DOOR_CELLS[k % len(DOOR_CELLS)])


def paint_shutter(rc: RowCanvas) -> None:
    for k in range(rc.w // PW):
        x0 = k * PW
        base, line = SHUTTERS[k % len(SHUTTERS)]
        rc.rect(x0, 0, PW, rc.h, base)
        for y in range(24, rc.h, 8):
            rc.rect(x0, y, PW, 2, line)
        rc.rect(x0, 0, PW, 22, SHUTTER_BOX)
        rc.rect(x0, 22, PW, 3, SHUTTER_RAIL)
        rc.rect(x0, rc.h - 8, PW, 8, SHUTTER_RAIL)
        rc.rect(x0, 0, 6, rc.h, SHUTTER_RAIL)
        rc.rect(x0 + PW - 6, 0, 6, rc.h, SHUTTER_RAIL)
        rc.rect(x0 + PW // 2 - 8, rc.h - 36, 16, 14, SHUTTER_BOX)
