from dataclasses import dataclass
from math import hypot

from your_package.osm.elev_field import HeightField
from your_package.osm.elev_poly import Point, length, resample

STEP_M = 5.0
WINDOW_STEPS = 2


@dataclass(frozen=True, slots=True)
class Profile:
    length_m: float
    z_start: float
    z_end: float
    z_min: float
    z_max: float
    max_slope: float

    @property
    def mean_slope(self) -> float:
        return (self.z_end - self.z_start) / self.length_m if self.length_m > 0 else 0.0


def profile(points: list[Point], field: HeightField) -> Profile:
    """Heights every 5 m along the line; max slope is over 10 m windows."""
    pts = resample(points, STEP_M)
    zs = [field.at(x, y) for x, y in pts]
    worst = 0.0
    for k in range(len(pts) - WINDOW_STEPS):
        a, b = pts[k], pts[k + WINDOW_STEPS]
        run = hypot(b[0] - a[0], b[1] - a[1])
        if run > 1e-6:
            worst = max(worst, abs(zs[k + WINDOW_STEPS] - zs[k]) / run)
    return Profile(length(points), zs[0], zs[-1], min(zs), max(zs), worst)
