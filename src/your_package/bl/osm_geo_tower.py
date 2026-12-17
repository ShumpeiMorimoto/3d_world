from your_package.bl.osm_geo_edge import DECAL, DECAL3, Edge
from your_package.bl.osm_geo_trim_tower import trim_curtain
from your_package.bl.osm_plan_style import band_color

BASE_MAX_M = 14.0
BASE_SHARE = 0.2
CROWN_M = 4.0
BASE_BAND_M = 0.6


def tower(e: Edge) -> None:
    look = e.plan.look
    base_h = min(BASE_MAX_M, e.roof_z * BASE_SHARE)
    crown_z = e.roof_z - CROWN_M
    e.rect(0.0, e.length, 0.0, base_h, DECAL, look.base)
    e.rect(0.0, e.length, base_h, base_h + BASE_BAND_M, DECAL3, look.crown)
    spandrel = look.spandrel or band_color(e.plan.wall)
    trim_curtain(e, base_h + BASE_BAND_M, crown_z)
    e.rect(0.0, e.length, crown_z, e.top, DECAL3, look.crown)
    if look.parapet:
        e.rect(0.0, e.length, e.top, e.top + look.parapet, 0.0, look.crown)
    e.rect(0.0, e.length, crown_z + CROWN_M * 0.45, crown_z + CROWN_M * 0.7, DECAL3, spandrel)
