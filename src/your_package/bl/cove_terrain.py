import math

from your_package.bl.cove_noise import fbm

SIZE = 320.0
RES = 257
SEED = 11
WATER_Z = 0.0
SEABED = -4.5
BAY = (0.0, 10.0)
BAY_R = 56.0
CHAN_HALF = 30.0
CHAN_END = -220.0
ISLE = (0.0, 20.0)
ISLE_R = 128.0
BEACH_W = 12.0
TERRACE_W = 30.0
BEACH_TOP = 2.4
TERRACE_Z = 4.6
TERRACE_TILT = 0.9
STEP_W = 3.0
CLIFF_W = 8.0
PLATEAU_Z = 15.1
TERRACE_END_Z = TERRACE_Z + TERRACE_TILT


def smooth(e0: float, e1: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def bay_distance(x: float, y: float) -> float:
    disc = math.hypot(x - BAY[0], y - BAY[1]) - BAY_R
    py = min(max(y, CHAN_END), BAY[1])
    return min(disc, math.hypot(x - BAY[0], y - py) - CHAN_HALF)


def coast_distance(x: float, y: float) -> float:
    return ISLE_R - math.hypot(x - ISLE[0], y - ISLE[1])


def beach_width(y: float) -> float:
    return BEACH_W * smooth(BAY[1] + 5.0, BAY[1] + 45.0, y)


def terrace_width(y: float) -> float:
    return TERRACE_W * smooth(BAY[1] + 25.0, BAY[1] + 60.0, y)


def cliff_foot(y: float) -> float:
    return beach_width(y) + terrace_width(y)


def _profile(a: float, y: float, warp: float) -> float:
    fb = smooth(BAY[1] + 5.0, BAY[1] + 45.0, y)
    ft = smooth(BAY[1] + 25.0, BAY[1] + 60.0, y)
    bw = max(BEACH_W * fb, 0.5)
    tw = TERRACE_W * ft
    if a < 0.0:
        return SEABED * smooth(0.0, 18.0, -a)
    beach = BEACH_TOP * fb * min(1.0, a / bw)
    step = (TERRACE_Z - BEACH_TOP * fb) * ft * smooth(bw, bw + STEP_W, a)
    tilt = TERRACE_TILT * ft * min(1.0, max(0.0, (a - bw - STEP_W) / max(tw, 1.0)))
    rest = BEACH_TOP * fb + (TERRACE_Z - BEACH_TOP * fb) * ft + TERRACE_TILT * ft
    foot = bw + tw
    cliff = (PLATEAU_Z - rest) * smooth(foot, foot + CLIFF_W, a + warp)
    return beach + step + tilt + cliff


def raw_height(x: float, y: float, seed: int = SEED) -> float:
    n1 = fbm(x, y, seed + 1, 10.7, 3)
    n2 = fbm(x, y, seed + 2, 8.9, 2)
    n3 = fbm(x, y, seed + 3, 26.0, 3)
    a = bay_distance(x, y)
    b = coast_distance(x, y) + 7.0 * n3
    inner = _profile(a, y, 3.2 * n2 * 1.8)
    outer = SEABED + (PLATEAU_Z + 2.0 - SEABED) * smooth(-2.0, 13.0, b + 2.0 * n2)
    z = min(inner, outer)
    foot = cliff_foot(y)
    top = smooth(foot + CLIFF_W - 1.0, foot + CLIFF_W + 5.0, a)
    return z + n1 * 1.6 * (0.12 + 1.0 * top) * smooth(0.3, 2.5, z)
