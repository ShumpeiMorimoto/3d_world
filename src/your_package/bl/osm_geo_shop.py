from your_package.bl.osm_geo_edge import DECAL, DECAL3, Edge
from your_package.bl.osm_geo_trim_shop import trim_service_band, trim_storefront
from your_package.bl.osm_geo_trim_sign import sign_band
from your_package.bl.osm_plan_style import DOOR, KICK

MIN_SHOP_M = 4.0
KICK_H = 0.5
GLASS_TOP = 2.5
SIGN_TOP = 3.4


def shopfront(e: Edge) -> None:
    """Ground band 0-2.5 m: kick plate, glass, pilasters, door, and a coloured sign band."""
    top = min(SIGN_TOP, e.roof_z)
    glass_top = min(GLASS_TOP, top - 0.3)
    if glass_top < KICK_H + 0.4:
        return
    margin = 0.4
    lo, hi = margin, e.length - margin
    e.rect(0.0, e.length, 0.0, KICK_H, DECAL, KICK)
    trim_storefront(e, lo, hi, glass_top)
    sign_band(e, glass_top + 0.1, top)


def service_front(e: Edge) -> None:
    """Back and side walls: dark kick plate with a window band so no plain wall remains."""
    top = min(2.4, e.roof_z - 0.2)
    if e.length < 2.5 or top < 1.6:
        return
    e.rect(0.0, e.length, 0.0, 0.5, DECAL, KICK)
    trim_service_band(e, 0.6, e.length - 0.6, 1.0, top)
    if e.near and e.length >= 5.0:
        u = e.rng.uniform(1.5, e.length - 1.5)
        e.rect(u - 0.5, u + 0.5, 0.0, min(2.2, top), DECAL3, DOOR)
