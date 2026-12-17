from dataclasses import dataclass

from your_package.shot_review.flat_metrics import flat_fraction
from your_package.shot_review.grid import Grid
from your_package.shot_review.haze_metrics import HazeMetrics, haze_metrics
from your_package.shot_review.sky import sky_mask

THRESHOLDS: dict[str, float | None] = {
    "haze_spread_max": 0.30,
    "haze_black_level_min": 0.53,
    "flat_fraction_max": None,
}


@dataclass(frozen=True)
class Review:
    sky_frac: float
    haze: HazeMetrics
    flat: float
    defects: tuple[str, ...]


def judge(haze: HazeMetrics, flat: float) -> tuple[str, ...]:
    out: list[str] = []
    spread_max = THRESHOLDS["haze_spread_max"]
    black_min = THRESHOLDS["haze_black_level_min"]
    flat_max = THRESHOLDS["flat_fraction_max"]
    if (spread_max is not None and haze.luma_spread < spread_max) or (
        black_min is not None and haze.black_level >= black_min
    ):
        out.append("haze")
    if flat_max is not None and flat > flat_max:
        out.append("flat")
    return tuple(out)


def review_grid(grid: Grid) -> Review:
    sky = sky_mask(grid)
    haze = haze_metrics(grid, sky)
    flat = flat_fraction(grid, sky)
    return Review(sum(sky) / len(sky), haze, flat, judge(haze, flat))
