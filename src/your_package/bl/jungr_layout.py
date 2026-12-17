import math

from your_package.bl.footprint import Box
from your_package.bl.height_pads import PadMap
from your_package.bl.jungr_terrain import HALF, RIM_START, raw_height, river_dist, water_half
from your_package.bl.jungr_types import SOLID, Item
from your_package.bl.layout_core import Layout

Lay = Layout[Item]
EDGE = HALF - 6.0


def forbid(x: float, y: float) -> bool:
    return river_dist(x, y) < water_half(y) + 0.5 or abs(x) > EDGE or abs(y) > EDGE


def new_layout() -> Lay:
    return Layout(PadMap(raw_height), SOLID, forbid)


def rim(x: float, y: float) -> float:
    return max(abs(x), abs(y)) - RIM_START


def box(x: float, y: float, rot: float, w: float, d: float) -> Box:
    return Box(x, y, rot, w, d)


def polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)
