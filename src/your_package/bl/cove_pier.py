import math

from your_package.bl.cove_place import Layout
from your_package.bl.cove_terrain import BAY, BAY_R, WATER_Z
from your_package.bl.cove_types import DRAFT, SIZES, Item
from your_package.bl.footprint import corners

PIER_X = 0.0
DECK_ABOVE_WATER = 1.2
PIER_Z = WATER_Z - DECK_ABOVE_WATER
SEGMENTS = 6
SEG_LEN = 6.0
SHIP_GAP_X = 6.6
HULL_MARGIN = 0.8
SLOOP = (-26.0, 24.0, 25.0)
RAFT_PHI = 25.0
RAFT_OFFSHORE = 9.0
WRECK_PHI = 150.0


def depth(L: Layout, x: float, y: float) -> float:
    return WATER_Z - L.h(x, y)


def shore_y(L: Layout, x: float, level: float = DECK_ABOVE_WATER) -> float:
    y = BAY[1] + BAY_R + 20.0
    while L.h(x, y) >= level and y > BAY[1]:
        y -= 0.25
    return y


def hull_depth_ok(L: Layout, item: Item, extra: float) -> bool:
    b = item.box
    pts = [*corners(b), (b.x, b.y)]
    return all(depth(L, px, py) >= DRAFT[item.name] + extra for px, py in pts)


def plan_pier(L: Layout) -> float:
    y_land = shore_y(L, PIER_X)
    for k in range(SEGMENTS):
        L.add(Item("pier_straight", PIER_X, y_land - 3.0 - SEG_LEN * k, 0.0, z=PIER_Z))
    y_end = y_land - SEG_LEN * SEGMENTS - SIZES["pier_end"][1] / 2 - 0.15
    L.add(Item("pier_end", PIER_X, y_end, 0.0, z=PIER_Z))
    stairs_y = y_land - 3.0 - SEG_LEN * 2
    stairs = L.add(Item("pier_stairs", PIER_X - 3.5, stairs_y, -90.0, z=PIER_Z + 0.0))
    dx = stairs.x - 2.0 - SIZES["dinghy"][0] / 2 - 0.3
    L.add(Item("dinghy", dx, stairs_y, 0.0, z=WATER_Z - 0.3))
    y_c = y_land
    while True:
        ship = Item("galleon", PIER_X + SHIP_GAP_X, y_c, 0.0, z=WATER_Z - 2.0)
        if hull_depth_ok(L, ship, HULL_MARGIN):
            break
        y_c -= 0.5
    L.add(ship)
    return y_land


def plan_boats(L: Layout) -> None:
    sx, sy, rot = SLOOP
    L.add(Item("sloop", sx, sy, rot, z=WATER_Z - 1.4))
    p = math.radians(RAFT_PHI)
    r = BAY_R - RAFT_OFFSHORE
    L.add(Item("raft", BAY[0] + r * math.cos(p), BAY[1] + r * math.sin(p), 30.0, z=WATER_Z - 0.2))


def plan_wreck(L: Layout) -> None:
    p = math.radians(WRECK_PHI)
    r = BAY_R + 3.2
    x, y = BAY[0] + r * math.cos(p), BAY[1] + r * math.sin(p)
    item = Item("wreck_hull", x, y, WRECK_PHI, dz=-0.3)
    pad = L.footprint_pad(item, margin=1.0, blend=3.0)
    L.add(item, pad)
