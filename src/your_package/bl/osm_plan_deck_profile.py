from collections.abc import Callable
from math import ceil

from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_types import Point
from your_package.bl.osm_plan_viaduct_line import arc_length, point_at

SAMPLE_M = 3.0
WINDOW_M = 60.0
MAX_SLOPE = 0.045


def deck_profile(
    pts: tuple[Point, ...], ground: Ground, offset: float, window: float = WINDOW_M
) -> Callable[[float], float]:
    """Deck height by arc length: smoothed ground along the line plus `offset`, grade-limited."""
    length = arc_length(pts)
    n = max(1, ceil(length / SAMPLE_M))
    ds = length / n
    raw = [ground(*point_at(pts, ds * k)[0]) for k in range(n + 1)]
    r = max(1, round(window / 2 / ds))
    z = [
        sum(raw[max(0, k - r) : k + r + 1]) / len(raw[max(0, k - r) : k + r + 1])
        for k in range(n + 1)
    ]
    step = MAX_SLOPE * ds
    for k in range(1, n + 1):
        z[k] = min(max(z[k], z[k - 1] - step), z[k - 1] + step)
    for k in range(n - 1, -1, -1):
        z[k] = min(max(z[k], z[k + 1] - step), z[k + 1] + step)

    def at(s: float) -> float:
        f = min(max(s / ds, 0.0), float(n))
        i = min(int(f), n - 1) if n > 0 else 0
        t = f - i
        return offset + z[i] * (1 - t) + z[i + 1] * t

    return at


def footbridge_z(pts: tuple[Point, ...], ground: Ground, offset: float) -> float:
    return offset + max(ground(*pts[0]), ground(*pts[-1]))
