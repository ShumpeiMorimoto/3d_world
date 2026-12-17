from dataclasses import dataclass

from your_package.shot_review.grid import Grid
from your_package.shot_review.sky import luma, saturation

WHITE_MIN_CHANNEL = 200


@dataclass(frozen=True)
class HazeMetrics:
    luma_spread: float
    black_level: float
    mean_sat: float
    white_frac: float


def haze_metrics(grid: Grid, skip: list[bool] | None = None) -> HazeMetrics:
    lumas: list[float] = []
    sat_sum = 0.0
    white = 0
    for i in range(grid.width * grid.height):
        if skip is not None and skip[i]:
            continue
        r, g, b = grid.rgb[i * 3 : i * 3 + 3]
        lumas.append(luma(r, g, b))
        sat_sum += saturation(r, g, b)
        white += min(r, g, b) >= WHITE_MIN_CHANNEL
    if not lumas:
        return HazeMetrics(0.0, 0.0, 0.0, 0.0)
    lumas.sort()
    n = len(lumas)
    p5 = lumas[round(0.05 * (n - 1))]
    p95 = lumas[round(0.95 * (n - 1))]
    return HazeMetrics(p95 - p5, p5, sat_sum / n, white / n)
