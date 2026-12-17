import math

from your_package.bl.cove_noise import fbm
from your_package.bl.height_pads import smooth

SIZE = 360.0
RES = 289
SEED = 17
RIVER_TERMS = ((12.0, 40.0, 0.5), (4.0, 15.0, 1.3))
ICE_HALF = 2.8
BANK_HALF = 4.2
CHANNEL_DEPTH = 0.6
ICE_END = 105.0
FLOOR_TILT = 0.03
STREET_U = 22.0


def river_x(y: float) -> float:
    return sum(a * math.sin(y / p + ph) for a, p, ph in RIVER_TERMS)


def river_dx(y: float) -> float:
    return sum(a / p * math.cos(y / p + ph) for a, p, ph in RIVER_TERMS)


def river_dist(x: float, y: float) -> float:
    return abs(x - river_x(y)) / math.sqrt(1.0 + river_dx(y) ** 2)


def floor_z(y: float) -> float:
    return FLOOR_TILT * y


def bed_z(y: float) -> float:
    return floor_z(y) - CHANNEL_DEPTH


def street_u(y: float) -> float:
    return STREET_U + 4.0 * math.sin(y / 28.0 + 1.0)


def spine(y: float) -> tuple[float, float]:
    return (river_x(y) + street_u(y), y)


def spine_normal(y: float) -> tuple[float, float]:
    dxdy = river_dx(y) + 4.0 / 28.0 * math.cos(y / 28.0 + 1.0)
    n = math.hypot(1.0, dxdy)
    return (1.0 / n, -dxdy / n)


def side_rise(u: float) -> float:
    if u >= 0.0:
        return (
            3.0 * smooth(24.0, 50.0, u)
            + 14.0 * smooth(45.0, 125.0, u)
            + 52.0 * smooth(100.0, 215.0, u)
        )
    w = -u
    return (
        12.0 * smooth(17.0, 29.0, w) + 9.0 * smooth(29.0, 75.0, w) + 52.0 * smooth(70.0, 200.0, w)
    )


def raw_height(x: float, y: float, seed: int = SEED) -> float:
    u = x - river_x(y)
    d = abs(u) / math.sqrt(1.0 + river_dx(y) ** 2)
    rise = side_rise(u) + 62.0 * smooth(100.0, 175.0, abs(y))
    n1 = fbm(x, y, seed + 1, 22.0, 3)
    n2 = fbm(x, y, seed + 2, 7.0, 2)
    bump = (0.4 * n1 + 0.15 * n2) * (1.0 + 0.09 * rise) * smooth(4.5, 12.0, d)
    z = floor_z(y) + rise + bump
    chan = (1.0 - smooth(ICE_HALF, BANK_HALF, d)) * (1.0 - smooth(ICE_END - 15.0, ICE_END, abs(y)))
    return z * (1.0 - chan) + bed_z(y) * chan
