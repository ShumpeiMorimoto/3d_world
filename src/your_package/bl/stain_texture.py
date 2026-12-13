from pathlib import Path

import numpy as np

from your_package.bl.derived_textures import cached, load_map

PACKS = ("Leaking001", "Leaking003", "Leaking004", "Leaking005")
TILE_PX = 512
SOOT = np.array([1.0, 0.96, 0.9], dtype=np.float32)


def _atlas(gain: float) -> np.ndarray:
    n = TILE_PX
    out = np.zeros((2 * n, 2 * n, 4), dtype=np.float32)
    for i, pack in enumerate(PACKS):
        color = load_map(pack, "Color", n)[..., :3]
        alpha = load_map(pack, "Opacity", n)[..., 0]
        lum = color @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
        rgb = np.clip(lum * 0.45, 0.0, 0.2)[..., None] * SOOT
        ty, tx = divmod(i, 2)
        out[ty * n : (ty + 1) * n, tx * n : (tx + 1) * n, :3] = rgb
        out[ty * n : (ty + 1) * n, tx * n : (tx + 1) * n, 3] = np.clip(alpha * gain, 0.0, 1.0)
    return out


def stain_atlas(strong: bool) -> Path:
    gain = 0.95 if strong else 0.5
    return cached(f"stain_atlas_{'strong' if strong else 'light'}", lambda: _atlas(gain))
