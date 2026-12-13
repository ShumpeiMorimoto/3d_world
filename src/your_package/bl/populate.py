from dataclasses import dataclass

import bpy
import numpy as np

from . import assets, scatter
from .fields import Field2D


@dataclass
class ScatterSpec:
    key: str
    asset_id: str
    count: int
    min_dist: float
    scale: tuple[float, float]
    max_slope: float
    density: scatter.Density
    sink: float = 0.0
    tilt_deg: float = 0.0
    max_tris: int | None = None
    res: str = "1k"
    min_height: float = 0.0
    skip_variants: tuple[int, ...] = ()


def populate(
    specs: list[ScatterSpec],
    heights: Field2D,
    collection: bpy.types.Collection,
    seed: int,
) -> dict[str, int]:
    rng = np.random.default_rng(seed)
    placed: dict[str, int] = {}
    for spec in specs:
        variants = assets.import_model(spec.key, spec.asset_id, spec.res, spec.max_tris)
        variants = [
            v
            for i, v in enumerate(variants)
            if i not in spec.skip_variants and v.height >= spec.min_height
        ]
        pts = scatter.sample_points(rng, spec.count, heights.size, spec.density, spec.min_dist)
        placed[spec.key] = scatter.place_instances(
            [v.obj for v in variants],
            pts,
            heights,
            collection,
            rng,
            spec.scale,
            spec.max_slope,
            spec.sink,
            spec.tilt_deg,
        )
    return placed
