import math

from your_package.bl.cove_noise import fbm
from your_package.bl.height_pads import smooth

SIZE = 300.0
HALF = SIZE / 2
RES = 201
SEED = 23
FALLS_Y = 92.0
STEP = 9.0
CHANNEL_DEPTH = 1.2
WATER_DROP = 0.55
WHALF = 3.0
RIM_START = 100.0
RIM_RISE = 26.0
EAST_SHELF = 3.5
EAST_CLIFF = 20.0


def river_x(y: float) -> float:
    return 48.0 + 9.0 * math.sin(y / 42.0 + 0.8) + 3.5 * math.sin(y / 16.0 + 2.0)


def river_dx(y: float) -> float:
    return 9.0 / 42.0 * math.cos(y / 42.0 + 0.8) + 3.5 / 16.0 * math.cos(y / 16.0 + 2.0)


def river_dist(x: float, y: float) -> float:
    return abs(x - river_x(y)) / math.sqrt(1.0 + river_dx(y) ** 2)


def water_half(y: float) -> float:
    return WHALF + 3.5 * math.exp(-(((y - (FALLS_Y - 6.0)) / 6.0) ** 2))


def floor_z(y: float) -> float:
    return 0.01 * y + STEP * smooth(FALLS_Y - 2.0, FALLS_Y + 2.0, y)


def bank_z(y: float) -> float:
    return floor_z(y)


def water_z(y: float) -> float:
    return bank_z(y) - WATER_DROP


def raw_height(x: float, y: float, seed: int = SEED) -> float:
    u = x - river_x(y)
    d = abs(u) / math.sqrt(1.0 + river_dx(y) ** 2)
    edge = max(abs(x), abs(y))
    rim = RIM_RISE * smooth(RIM_START, HALF, edge) + 8.0 * smooth(RIM_START + 25.0, HALF, edge)
    east = EAST_SHELF * smooth(10.0, 32.0, u) + EAST_CLIFF * smooth(34.0, 46.0, u)
    west = 5.0 * smooth(70.0, 110.0, -x)
    n1 = fbm(x, y, seed + 1, 30.0, 3)
    n2 = fbm(x, y, seed + 2, 9.0, 2)
    bump = (0.9 * n1 + 0.25 * n2) * smooth(4.0, 12.0, d)
    z = floor_z(y) + rim + east + west + bump * (1.0 + 0.08 * (rim + east))
    carve = CHANNEL_DEPTH * smooth(0.0, 3.0, abs(y - FALLS_Y))
    h = water_half(y)
    return z - carve * (1.0 - smooth(h - 1.2, h + 1.2, d))
