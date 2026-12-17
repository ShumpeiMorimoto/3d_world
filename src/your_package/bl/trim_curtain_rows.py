from your_package.bl.trim_pixels import RowCanvas
from your_package.bl.trim_rows import CURTAIN_FLOORS
from your_package.osm.raster import Color

GLASS_V: Color = (104, 104, 104)
MULLION_V: Color = (255, 255, 255)
SPANDREL_V: Color = (232, 232, 232)
LINE_V: Color = (250, 250, 250)
SHADOW_V: Color = (96, 96, 96)

MULLION_PX = 14
SPANDREL_SHARE = 0.4
LINE_PX = 3
HEAVY_PX = 7


def _curtain(rc: RowCanvas, cell: int, mullion: int) -> None:
    rc.rect(0, 0, rc.w, rc.h, GLASS_V)
    floor = rc.h // CURTAIN_FLOORS
    band = round(floor * SPANDREL_SHARE)
    for f in range(CURTAIN_FLOORS):
        y = f * floor
        rc.rect(0, y, rc.w, band, SPANDREL_V)
        rc.rect(0, y, rc.w, LINE_PX, LINE_V)
        rc.rect(0, y + band, rc.w, LINE_PX, SHADOW_V)
    rc.rect(0, 0, rc.w, HEAVY_PX, LINE_V)
    for k in range(rc.w // cell):
        rc.rect(k * cell, 0, mullion, rc.h, MULLION_V)


def paint_tw_fine(rc: RowCanvas) -> None:
    _curtain(rc, 64, MULLION_PX)


def paint_tw_mid(rc: RowCanvas) -> None:
    _curtain(rc, 64, MULLION_PX)


def paint_tw_wide(rc: RowCanvas) -> None:
    _curtain(rc, 128, MULLION_PX + 4)
