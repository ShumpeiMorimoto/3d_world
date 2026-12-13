from collections.abc import Callable

import bpy
import numpy as np

from .fields import Field2D

Density = Callable[[np.ndarray, np.ndarray], np.ndarray]


def sample_points(
    rng: np.random.Generator,
    count: int,
    size: float,
    density: Density,
    min_dist: float,
    max_rounds: int = 40,
) -> np.ndarray:
    cell = max(min_dist, 1e-3)
    grid: dict[tuple[int, int], list[tuple[float, float]]] = {}
    pts: list[tuple[float, float]] = []
    batch = max(count * 4, 1000)
    for _ in range(max_rounds):
        if len(pts) >= count:
            break
        cand = rng.uniform(-size / 2, size / 2, (batch, 2))
        keep = rng.random(batch) < density(cand[:, 0], cand[:, 1])
        for x, y in cand[keep]:
            gx, gy = int(x // cell), int(y // cell)
            if any(
                (x - px) ** 2 + (y - py) ** 2 < min_dist**2
                for i in (-1, 0, 1)
                for j in (-1, 0, 1)
                for px, py in grid.get((gx + i, gy + j), ())
            ):
                continue
            grid.setdefault((gx, gy), []).append((x, y))
            pts.append((x, y))
            if len(pts) >= count:
                break
    return np.array(pts, dtype=float).reshape(-1, 2)


def place_instances(
    templates: list[bpy.types.Object],
    points: np.ndarray,
    heights: Field2D,
    collection: bpy.types.Collection,
    rng: np.random.Generator,
    scale_range: tuple[float, float],
    max_slope: float,
    sink: float = 0.0,
    tilt_deg: float = 0.0,
) -> int:
    if len(points) == 0:
        return 0
    slope = heights.slope(points[:, 0], points[:, 1])
    placed = 0
    for (x, y), s in zip(points, slope, strict=True):
        if s > max_slope:
            continue
        scale = rng.uniform(*scale_range)
        obj = templates[int(rng.integers(len(templates)))].copy()
        obj.location = (x, y, float(heights.sample(x, y)) - sink * scale)
        tilt = np.radians(rng.uniform(-tilt_deg, tilt_deg, 2))
        obj.rotation_euler = (tilt[0], tilt[1], rng.uniform(0, 2 * np.pi))
        obj.scale = (scale, scale, scale * rng.uniform(0.9, 1.1))
        collection.objects.link(obj)
        placed += 1
    return placed
