import bpy
import numpy as np

from . import terrain
from .fields import Field2D, make_field
from .footprint import Box
from .village_layout import Plot, distance_to_plots

SIZE = 360.0
RES = 361
TEX = 2048
SAND = np.array([0.87, 0.67, 0.43])
PACKED = np.array([0.68, 0.48, 0.28])


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def make_heights(seed: int, flat_r: float, rim_r: float, rim_height: float) -> Field2D:
    dunes = make_field(SIZE, RES, seed, base_cells=4, octaves=4)
    ripple = make_field(SIZE, RES, seed + 1, base_cells=24, octaves=2, lo=-1.0, hi=1.0)
    axis = (np.arange(RES) / (RES - 1) - 0.5) * SIZE
    xs, ys = np.meshgrid(axis, axis)
    rise = _smooth(flat_r, rim_r, np.hypot(xs, ys))
    dunes.values = dunes.values * rim_height * rise**1.5 + ripple.values * (0.03 + 0.6 * rise)
    return dunes


def _ground_image(
    boxes: list[Box], street_half: float, plaza_half: float, seed: int
) -> bpy.types.Image:
    u = (np.arange(TEX) + 0.5) / TEX
    world = ((u + 0.5) % 1.0 - 0.5) * SIZE
    x, y = np.meshgrid(world, world)
    x, y = x.ravel(), y.ravel()
    plots = [Plot(b.x, b.y, np.radians(b.rot_deg), b.w, b.d) for b in boxes]
    r = np.hypot(x, y)
    plaza = 1.0 - _smooth(plaza_half - 1.0, plaza_half + 2.0, np.maximum(np.abs(x), np.abs(y)))
    street = (1.0 - _smooth(street_half - 0.5, street_half + 1.5, np.abs(y))) * (
        1.0 - _smooth(55.0, 85.0, r)
    )
    walls = 1.0 - _smooth(0.5, 3.5, distance_to_plots(x, y, plots))
    pack = np.clip(np.maximum.reduce([plaza, street, walls * 0.7]), 0.0, 1.0)
    macro = make_field(SIZE, 129, seed + 5, base_cells=7, octaves=3)
    grain = make_field(SIZE, TEX, seed + 6, base_cells=256, octaves=2)
    var = 0.92 + 0.16 * macro.sample(x, y) + 0.08 * (grain.values.ravel() - 0.5)
    base = SAND[None, :] * (1.0 - pack[:, None]) + PACKED[None, :] * pack[:, None]
    rgb = np.clip(base * var[:, None], 0.0, 1.0)
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    image = bpy.data.images.new("SandGround", TEX, TEX)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def sand_material(image: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("Sand")
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_ground(
    heights: Field2D, boxes: list[Box], street_half: float, plaza_half: float, seed: int
) -> bpy.types.Object:
    image = _ground_image(boxes, street_half, plaza_half, seed)
    return terrain.create_terrain("Terrain-col", heights, sand_material(image), uv_tile_m=SIZE)
