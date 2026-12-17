from collections.abc import Callable

from your_package.bl.osm_geo_edge import CORNICE_H, DECAL, Edge, floor_split
from your_package.bl.osm_geo_tower import tower
from your_package.bl.osm_geo_trim_facade import trim_window_rows
from your_package.bl.osm_geo_trim_sign import tall_sign, wall_sign
from your_package.bl.osm_geo_trim_styles import (
    trim_commercial_floors,
    trim_low_floors,
    trim_panel_floors,
)
from your_package.bl.osm_plan_style import BELT
from your_package.bl.osm_plan_types import Style


def zakkyo(e: Edge) -> None:
    trim_window_rows(e)
    g, fh, upper = floor_split(e)
    if e.role == "street" and e.near and upper >= 2 and e.length >= 5.0:
        tall_sign(e, g, fh, upper)
    if e.near:
        e.rect(0.0, e.length, e.top - CORNICE_H, e.top, DECAL, BELT)


def low_roof(e: Edge) -> None:
    trim_low_floors(e)


def panel(e: Edge) -> None:
    trim_panel_floors(e)
    e.rect(0.0, e.length, e.top - CORNICE_H, e.top, DECAL, e.plan.look.mull_color)


def commercial(e: Edge) -> None:
    g, fh, upper = floor_split(e)
    trim_commercial_floors(e)
    if e.role == "street" and e.length >= 7.0 and upper >= 2:
        wall_sign(e, g, fh, upper)
    e.rect(0.0, e.length, e.top - CORNICE_H, e.top, DECAL, BELT)


FACADES: dict[Style, Callable[[Edge], None]] = {
    "zakkyo": zakkyo,
    "tower": tower,
    "commercial": commercial,
    "low_roof": low_roof,
    "panel": panel,
}
