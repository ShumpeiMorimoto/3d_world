import numpy as np

from your_package.bl.cove_terrain import SIZE, WATER_Z
from your_package.bl.fields import Field2D, make_field

TEX = 2048
DEPTH_STOPS = (0.0, 0.8, 2.2, 4.5)
DEPTH_COLORS = (
    (0.34, 0.80, 0.72),
    (0.16, 0.66, 0.68),
    (0.06, 0.44, 0.62),
    (0.03, 0.24, 0.48),
)
FOAM = np.array([0.93, 0.95, 0.92])


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def depth_color(depth: np.ndarray) -> np.ndarray:
    cols = np.array(DEPTH_COLORS)
    d = np.clip(depth, DEPTH_STOPS[0], DEPTH_STOPS[-1])
    return np.stack([np.interp(d, DEPTH_STOPS, cols[:, k]) for k in range(3)], axis=-1)


def foam_amount(depth: np.ndarray, noise: np.ndarray) -> np.ndarray:
    edge = _smooth(-0.05, 0.03, depth) * (1.0 - _smooth(0.22, 0.55, depth + (noise - 0.5) * 0.5))
    outer_c = 1.0 - np.abs(depth - (0.95 + (noise - 0.5) * 0.5)) / 0.12
    outer = np.clip(outer_c, 0.0, 1.0) * 0.55 * _smooth(0.45, 0.65, noise)
    return np.clip(edge + outer, 0.0, 1.0)


def paint(heights: Field2D, seed: int) -> np.ndarray:
    u = (np.arange(TEX) + 0.5) / TEX
    world = ((u + 0.5) % 1.0 - 0.5) * SIZE
    x, y = np.meshgrid(world, world)
    x, y = x.ravel(), y.ravel()
    depth = WATER_Z - heights.sample(x, y)
    noise = make_field(SIZE, 513, seed + 21, base_cells=120, octaves=3).sample(x, y)
    swell = make_field(SIZE, 257, seed + 22, base_cells=30, octaves=2).sample(x, y)
    base = depth_color(depth + (swell - 0.5) * 0.7) * (0.96 + 0.08 * noise)[:, None]
    foam = foam_amount(depth, noise)[:, None]
    return np.clip(base * (1 - foam) + FOAM[None, :] * foam, 0.0, 1.0)
