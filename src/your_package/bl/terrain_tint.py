from collections.abc import Callable

import bpy
import numpy as np

from .fields import Field2D

TintFn = Callable[[np.ndarray, np.ndarray], np.ndarray]


def add_vertex_tint(obj: bpy.types.Object, heights: Field2D, fn: TintFn) -> None:
    n = heights.res
    axis = np.linspace(-heights.size / 2, heights.size / 2, n)
    xs, ys = np.meshgrid(axis, axis)
    rgb = fn(xs.ravel(), ys.ravel())
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    attr = obj.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", rgba.ravel())
