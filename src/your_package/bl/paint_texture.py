from pathlib import Path

import numpy as np

from your_package.bl.derived_textures import cached, load_map

PX = 1024
BAND = (0.34, 0.69)


def _rgba(pack: str, size: int, gain: float) -> np.ndarray:
    out = load_map(pack, "Color", size)
    out[..., :3] *= gain
    out[..., 3] = load_map(pack, "Opacity", size)[..., 0]
    return out


def _paint() -> np.ndarray:
    full = _rgba("RoadLines003", PX, 1.0)
    return full[:, int(PX * BAND[0]) : int(PX * BAND[1])]


def road_paint() -> Path:
    return cached("road_paint", _paint)


def asphalt_patch() -> Path:
    return cached("asphalt_patch", lambda: _rgba("AsphaltDamage001", 512, 0.42))


def manhole_round() -> Path:
    return cached("manhole_round", lambda: _rgba("ManholeCover009", 512, 0.85))


def manhole_rect() -> Path:
    return cached("manhole_rect", lambda: _rgba("ManholeCover007", 512, 0.9))
