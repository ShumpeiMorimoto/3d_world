from your_package.bl.osm_geo_edge import DECAL2, Edge
from your_package.bl.osm_geo_trim_face import cell_count, fit_cells, trim_rect
from your_package.bl.trim_rows import ROWS, SHOP_ROWS

SHOP_WEIGHTS = (5, 2, 3)
SERVICE_ROW = "win_ribbon"


def trim_storefront(e: Edge, lo: float, hi: float, top: float) -> None:
    row = e.rng.choices(SHOP_ROWS, SHOP_WEIGHTS)[0]
    tex = fit_cells(row, hi - lo, e.rng.randrange(cell_count(row)))
    v1 = min(1.0, top / ROWS[row].height_m)
    trim_rect(e, lo, hi, 0.0, top, DECAL2, row, None, tex, (0.0, v1))


def trim_service_band(e: Edge, lo: float, hi: float, z0: float, z1: float) -> None:
    tex = fit_cells(SERVICE_ROW, hi - lo, e.rng.randrange(cell_count(SERVICE_ROW)))
    trim_rect(e, lo, hi, z0, z1, DECAL2, SERVICE_ROW, None, tex)
