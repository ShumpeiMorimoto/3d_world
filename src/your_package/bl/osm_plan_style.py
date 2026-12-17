import random
from dataclasses import dataclass

from your_package.bl.osm_plan_types import Style

NEAR_RADIUS_M = 220.0
LEVEL_H = 3.5
ROOF_ALLOWANCE_M = 1.0
FLOORS_RANGE = (3, 7)
TOWER_MIN_H = 60.0
COMMERCIAL_MIN_H = 25.0
COMMERCIAL_MIN_AREA = 700.0
LOW_ROOF_MAX_H = 12.0
LOW_ROOF_MIN_AREA = 600.0
STREET_REACH_M = 7.0
PARTY_TOL_M = 0.6

WALLS = (
    "plaster",
    "plaster",
    "wall_lt",
    "wall_lt",
    "wall_lt",
    "gray",
    "gray",
    "sand",
    "ruin_lt",
    "ruin_lt",
    "tan",
    "brown",
    "dbrown",
    "stone",
    "char",
    "cream",
    "silver",
    "clay",
)
SIGNS = (
    "red",
    "yellow",
    "orange",
    "blue",
    "magenta",
    "lime",
    "cyan",
    "crimson",
    "teal",
    "purple",
    "pink",
    "white",
)
GLASSES = ("win_dk", "win_dk", "win_dk", "win_dk", "navy", "graphite")
BRIGHT_GLASSES = ("glass", "glass_dk")
BRIGHT_GLASS_SHARE = 0.08
TOWER_WALLS = ("glass_dk", "glass_dk", "indigo", "jade", "navy", "steel", "teal")
TOWER_GLASSES = ("glass_dk", "navy", "indigo")
TOWER_BASES = ("stone", "kawara_hi", "ruin_sand", "tan", "ruin_warm")
TOWER_CROWNS = ("graphite", "steel", "kawara")
TOWER_MULL_PITCHES = (4.0, 5.0, 6.0)
TOWER_MULL_W = 0.45
LIGHT_WALLS = frozenset({"steel", "silver", "wall_lt", "pearl", "white", "ice"})
MULL_COLORS = ("pearl", "silver", "wall_lt", "steel", "graphite")
MULL_PITCHES = (1.8, 2.4, 3.0, 4.0)
ROOFS = ("gray", "pave_mid", "stone", "rock_dk", "ruin_gray", "char")
ROOF_BOX_TOP = ("pearl", "silver", "plaster")
ROOF_BOX_SIDE = ("steel", "stone", "kawara_hi", "silver")
GROUND_COLOR = "pave_mid"
PEDESTRIAN_COLOR = "pave_warm"
ROAD_COLOR = "asphalt"
CURB_COLOR = "curb"
MARK_COLOR = "white"
KICK = "graphite"
FRAME = "steel"
DOOR = "navy"
BELT = "plaster"
LOW_BELT = "graphite"
PARAPET_M = 0.9


@dataclass(frozen=True, slots=True)
class StyleRule:
    roof_boxes: tuple[int, int]
    box_size: tuple[float, float]


STYLES: dict[Style, StyleRule] = {
    "zakkyo": StyleRule((2, 4), (1.2, 2.6)),
    "tower": StyleRule((2, 4), (2.5, 6.0)),
    "commercial": StyleRule((2, 5), (2.0, 5.0)),
    "low_roof": StyleRule((2, 5), (2.0, 5.0)),
    "panel": StyleRule((2, 4), (2.0, 5.0)),
}


def classify(height: float, area: float) -> Style:
    if height >= TOWER_MIN_H:
        return "tower"
    if height <= LOW_ROOF_MAX_H and area >= LOW_ROOF_MIN_AREA:
        return "low_roof"
    if COMMERCIAL_MIN_H <= height < TOWER_MIN_H and area >= COMMERCIAL_MIN_AREA:
        return "commercial"
    return "zakkyo"


def band_color(wall: str) -> str:
    return "graphite" if wall in LIGHT_WALLS else "pearl"


def building_rng(osm_id: int) -> random.Random:
    return random.Random(osm_id * 2654435761 % (2**32))


def fill_height(
    height: float | None, levels: float | None, rng: random.Random
) -> tuple[float, int]:
    floors_pick = rng.randint(*FLOORS_RANGE)
    if height is None:
        n = round(levels) if levels else floors_pick
        height = max(1, n) * LEVEL_H + ROOF_ALLOWANCE_M
    n = round(levels) if levels else max(1, round((height - ROOF_ALLOWANCE_M) / LEVEL_H))
    return height, max(1, n)


def roof_z(height: float) -> float:
    return height - min(PARAPET_M, height * 0.2)
