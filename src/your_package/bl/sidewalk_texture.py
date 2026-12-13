from pathlib import Path

import numpy as np

from your_package.bl.derived_textures import cached

SIZE = 1024
SLABS = 4
JOINT_PX = 5
TILE_M = 1.2


def _blur(rng: np.random.Generator, sigma: float) -> np.ndarray:
    spec = np.fft.rfft2(rng.standard_normal((SIZE, SIZE)))
    fy = np.fft.fftfreq(SIZE)[:, None]
    fx = np.fft.rfftfreq(SIZE)[None, :]
    out = np.fft.irfft2(
        spec * np.exp(-(fx**2 + fy**2) * (2 * np.pi * sigma) ** 2 / 2), s=(SIZE, SIZE)
    )
    return out / out.std()


def _joint_mask() -> np.ndarray:
    step = SIZE // SLABS
    idx = np.arange(SIZE)
    dist = np.minimum(idx % step, step - idx % step)
    line = np.clip(1.0 - (dist - JOINT_PX / 2) / 2.0, 0.0, 1.0)
    return np.maximum(line[:, None], line[None, :])


def _slab_gain(rng: np.random.Generator) -> np.ndarray:
    gains = rng.uniform(-0.04, 0.04, (SLABS, SLABS))
    return np.kron(gains, np.ones((SIZE // SLABS, SIZE // SLABS)))


def _height(rng: np.random.Generator) -> np.ndarray:
    return 1.0 - _joint_mask() + 0.02 * _blur(rng, 1.5)


def _diffuse() -> np.ndarray:
    rng = np.random.default_rng(5)
    joint = _joint_mask()
    base = 0.47 + _slab_gain(rng) + 0.03 * _blur(rng, 1.2) + 0.025 * _blur(rng, 40.0)
    base = base * (1.0 - 0.55 * joint)
    out = np.ones((SIZE, SIZE, 4), dtype=np.float32)
    out[..., 0] = base * 1.0
    out[..., 1] = base * 0.99
    out[..., 2] = base * 0.96
    return out


def _normal() -> np.ndarray:
    h = _height(np.random.default_rng(6))
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 6.0
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 6.0
    n = np.stack([-dx, -dy, np.ones_like(h)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    out = np.ones((SIZE, SIZE, 4), dtype=np.float32)
    out[..., :3] = n * 0.5 + 0.5
    return out


def _rough() -> np.ndarray:
    rng = np.random.default_rng(7)
    out = np.ones((SIZE, SIZE, 4), dtype=np.float32)
    out[..., :3] = (0.86 + 0.05 * _blur(rng, 3.0))[..., None]
    return out


def sidewalk_maps() -> dict[str, Path]:
    return {
        "Diffuse": cached("sidewalk_diffuse", _diffuse),
        "nor_gl": cached("sidewalk_normal", _normal, "Non-Color"),
        "Rough": cached("sidewalk_rough", _rough, "Non-Color"),
    }
