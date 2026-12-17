import math

CORE = (-64.0, 92.0, -22.0, 22.0)
RIVER_X = 24.0
BRIDGE_LEN = 8.4
BRIDGE_WIDTH = 3.4
ABUTMENT = 1.2
BANK = 0.6
RIVER_HALF = (BRIDGE_LEN - 2 * ABUTMENT) / 2 - BANK
WATER_Z = -0.4
BED_Z = -1.0
PLATEAU_X = 44.0
PLATEAU_Z = 1.4
HILL_H = 24.0


def smooth(e0: float, e1: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def core_distance(x: float, y: float) -> float:
    x0, x1, y0, y1 = CORE
    dx = max(x0 - x, 0.0, x - x1)
    dy = max(y0 - y, 0.0, y - y1)
    return math.hypot(dx, dy)


def hill(x: float, y: float) -> float:
    return HILL_H * smooth(4.0, 50.0, core_distance(x, y)) ** 1.2


def height(x: float, y: float) -> float:
    z = hill(x, y) + PLATEAU_Z * smooth(PLATEAU_X - 1.2, PLATEAU_X + 0.4, x)
    mask = 1.0 - smooth(2.0, 10.0, core_distance(x, y))
    bank = 1.0 - smooth(RIVER_HALF, RIVER_HALF + BANK, abs(x - RIVER_X))
    return z + BED_Z * bank * mask


def in_river(x: float, y: float, margin: float = 0.0) -> bool:
    return abs(x - RIVER_X) < RIVER_HALF + BANK + margin and abs(y) < 30.0


def bridge_deck(x: float) -> float:
    return 0.45 + 1.75 * (1 - ((x - RIVER_X) / 4.0) ** 2)
