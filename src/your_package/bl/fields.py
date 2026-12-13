from dataclasses import dataclass

import numpy as np


@dataclass
class Field2D:
    values: np.ndarray
    size: float

    @property
    def res(self) -> int:
        return self.values.shape[0]

    def sample(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        n = self.res - 1
        fx = np.clip((np.asarray(x, dtype=float) / self.size + 0.5) * n, 0, n - 1e-6)
        fy = np.clip((np.asarray(y, dtype=float) / self.size + 0.5) * n, 0, n - 1e-6)
        ix, iy = fx.astype(int), fy.astype(int)
        tx, ty = fx - ix, fy - iy
        v = self.values
        top = v[iy, ix] * (1 - tx) + v[iy, ix + 1] * tx
        bottom = v[iy + 1, ix] * (1 - tx) + v[iy + 1, ix + 1] * tx
        return top * (1 - ty) + bottom * ty

    def slope(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        step = self.size / (self.res - 1)
        dx = (self.sample(x + step, y) - self.sample(x - step, y)) / (2 * step)
        dy = (self.sample(x, y + step) - self.sample(x, y - step)) / (2 * step)
        return np.hypot(dx, dy)


def fbm(
    res: int, seed: int, base_cells: int = 4, octaves: int = 5, persistence: float = 0.5
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    total = np.zeros((res, res))
    amp, norm = 1.0, 0.0
    t = np.linspace(0.0, 1.0, res)
    for octave in range(octaves):
        cells = base_cells * 2**octave
        grid = rng.random((cells + 2, cells + 2))
        g = t * cells
        i = np.minimum(g.astype(int), cells - 1)
        f = g - i
        f = f * f * (3 - 2 * f)
        rows = grid[i] * (1 - f)[:, None] + grid[i + 1] * f[:, None]
        layer = rows[:, i] * (1 - f)[None, :] + rows[:, i + 1] * f[None, :]
        total += layer * amp
        norm += amp
        amp *= persistence
    return total / norm


def make_field(
    size: float,
    res: int,
    seed: int,
    base_cells: int = 4,
    octaves: int = 5,
    lo: float = 0.0,
    hi: float = 1.0,
) -> Field2D:
    raw = fbm(res, seed, base_cells, octaves)
    raw = (raw - raw.min()) / (raw.max() - raw.min())
    return Field2D(lo + raw * (hi - lo), size)
