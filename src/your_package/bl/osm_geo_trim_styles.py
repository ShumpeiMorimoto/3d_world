from your_package.bl.osm_geo_edge import CORNICE_H, DECAL, Edge, floor_split
from your_package.bl.osm_geo_trim_face import cell_count, fit_cells, trim_rect
from your_package.bl.osm_geo_trim_glass import glass_tint
from your_package.bl.osm_plan_style import BELT, LOW_BELT

RIBBON_M = 2.4
PANEL_INSET_M = 0.45
LOW_SIDE_M = 0.6
LOW_SILL_M = 0.9
LOW_HEAD_M = 0.6


def _band(e: Edge, row: str, lo: float, hi: float, z0: float, z1: float) -> None:
    tex = fit_cells(row, hi - lo, e.rng.randrange(cell_count(row)))
    trim_rect(e, lo, hi, z0, z1, DECAL, row, glass_tint(e.plan), tex)


def trim_commercial_floors(e: Edge) -> None:
    g, fh, upper = floor_split(e)
    for f in range(0, upper, 2):
        z0 = g + f * fh
        if e.length > 3.0 and fh > 2.2:
            _band(e, "com_ribbon", 0.0, e.length, z0, z0 + RIBBON_M)
        else:
            e.rect(0.0, e.length, z0, z0 + CORNICE_H, DECAL, BELT)


def trim_panel_floors(e: Edge) -> None:
    g, fh, upper = floor_split(e)
    look = e.plan.look
    for f in range(upper):
        z0 = g + f * fh
        e.rect(0.0, e.length, z0, z0 + 0.3, DECAL, look.mull_color)
        if fh < 2.4 or e.length < 3.0 or (not e.near and f % 2):
            continue
        _band(e, "pan_win", PANEL_INSET_M, e.length - PANEL_INSET_M, z0 + 0.4, z0 + fh - 0.4)


def trim_low_floors(e: Edge) -> None:
    g, fh, upper = floor_split(e)
    for f in range(upper):
        z0 = g + f * fh
        e.rect(0.0, e.length, z0, z0 + CORNICE_H, DECAL, BELT)
        if fh < 2.2 or e.length < 2.4:
            continue
        lo, hi = LOW_SIDE_M, e.length - LOW_SIDE_M
        _band(e, "low_win", lo, hi, z0 + LOW_SILL_M, z0 + fh - LOW_HEAD_M)
    band_z = max(e.roof_z - 0.2, 0.5)
    e.rect(0.0, e.length, band_z, e.top, DECAL, LOW_BELT)
