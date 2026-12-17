from your_package.bl.trim_pixels import RowCanvas, shade
from your_package.osm.raster import Color

TILE_A: Color = (244, 244, 242)
TILE_B: Color = (238, 238, 236)
TILE_C: Color = (248, 248, 246)
JOINT: Color = (136, 136, 134)
PANEL_A: Color = (246, 246, 244)
PANEL_B: Color = (236, 236, 234)
PANEL_C: Color = (241, 241, 239)
PANEL_JOINT: Color = (124, 124, 122)
PAINT: Color = (246, 246, 244)
PAINT_RAIL: Color = (190, 190, 188)
PAINT_LIGHT: Color = (252, 252, 250)

TILE_PX = 16
TILE_SHADES = (TILE_A, TILE_B, TILE_C)
PANEL_W = 64
PANEL_H = 32


def paint_tile(rc: RowCanvas) -> None:
    rc.rect(0, 0, rc.w, rc.h, TILE_A)
    per_row = rc.w // TILE_PX
    for c in range(rc.h // TILE_PX):
        off = TILE_PX // 2 if c % 2 else 0
        for k in range(per_row + 1):
            x = k * TILE_PX - off
            color = TILE_SHADES[shade(c, k % per_row, 3)]
            rc.rect(x, c * TILE_PX, TILE_PX, TILE_PX, color)
            rc.rect(x, c * TILE_PX, 1, TILE_PX, JOINT)
            rc.rect(x, c * TILE_PX, TILE_PX, 1, JOINT)


def paint_panel(rc: RowCanvas) -> None:
    per_row = rc.w // PANEL_W
    for c in range(rc.h // PANEL_H):
        for k in range(per_row):
            color = (PANEL_A, PANEL_B, PANEL_C)[shade(c, k, 3)]
            rc.rect(k * PANEL_W, c * PANEL_H, PANEL_W, PANEL_H, color)
            rc.rect(k * PANEL_W, c * PANEL_H, 2, PANEL_H, PANEL_JOINT)
            rc.rect(k * PANEL_W, c * PANEL_H, PANEL_W, 2, PANEL_JOINT)


def paint_paint(rc: RowCanvas) -> None:
    rc.rect(0, 0, rc.w, rc.h, PAINT)
    rc.rect(0, 0, rc.w, 2, PAINT_RAIL)
    rc.rect(0, 2, rc.w, 2, PAINT_LIGHT)
