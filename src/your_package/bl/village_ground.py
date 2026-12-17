import bpy
import numpy as np

from . import terrain
from .fields import Field2D, make_field
from .footprint import Box
from .village_plan import PLAZA_HALF, ROAD_END, Plan

SIZE = 320.0
RES = 321
TEX = 2048
GRASS_A = np.array([0.30, 0.54, 0.20])
GRASS_B = np.array([0.60, 0.76, 0.32])
GRASS_DRY = np.array([0.66, 0.70, 0.34])
DIRT = np.array([0.64, 0.48, 0.32])
COBBLE = np.array([0.66, 0.60, 0.52])
SOIL = np.array([0.42, 0.29, 0.19])


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def make_heights(seed: int) -> Field2D:
    base = make_field(SIZE, RES, seed, base_cells=5, octaves=4)
    fine = make_field(SIZE, RES, seed + 1, base_cells=18, octaves=2, lo=-1.0, hi=1.0)
    axis = (np.arange(RES) / (RES - 1) - 0.5) * SIZE
    xs, ys = np.meshgrid(axis, axis)
    r = np.hypot(xs, ys)
    mid = _smooth(55.0, 100.0, r)
    rim = _smooth(100.0, 155.0, r)
    base.values = (
        (base.values - 0.5) * (0.5 + 5.0 * mid)
        + 26.0 * rim**1.5 * (0.55 + base.values)
        + fine.values * (0.04 + 0.5 * mid)
    )
    return base


def _sdf(x: np.ndarray, y: np.ndarray, b: Box) -> np.ndarray:
    c, s = np.cos(np.radians(b.rot_deg)), np.sin(np.radians(b.rot_deg))
    dx, dy = x - b.x, y - b.y
    lx, ly = c * dx + s * dy, -s * dx + c * dy
    qx, qy = np.abs(lx) - b.w / 2, np.abs(ly) - b.d / 2
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def _ground_image(plan: Plan, seed: int) -> bpy.types.Image:
    u = (np.arange(TEX) + 0.5) / TEX
    world = ((u + 0.5) % 1.0 - 0.5) * SIZE
    x, y = np.meshgrid(world, world)
    x, y = x.ravel(), y.ravel()
    wob = make_field(SIZE, 257, seed + 3, base_cells=40, octaves=2, lo=-0.5, hi=0.5)
    w = wob.sample(x, y)
    macro = make_field(SIZE, 129, seed + 5, base_cells=9, octaves=3).sample(x, y)
    grain = make_field(SIZE, TEX, seed + 6, base_cells=300, octaves=2).values.ravel()
    r = np.hypot(x, y)
    fade = 1.0 - _smooth(ROAD_END - 8.0, ROAD_END + 16.0, r)
    road = np.minimum.reduce([_sdf(x, y, b) for b in plan.roads]) + w
    path = (1.0 - _smooth(-0.3, 0.9, road)) * fade
    yard = np.minimum.reduce([_sdf(x, y, h.box) for h in plan.houses]) + w * 2
    worn = (1.0 - _smooth(0.5, 3.5, yard)) * 0.55
    patch = make_field(SIZE, 257, seed + 8, base_cells=60, octaves=2).sample(x, y)
    macro = _smooth(0.25, 0.75, macro)
    grass = GRASS_A[None, :] * (1 - macro[:, None]) + GRASS_B[None, :] * macro[:, None]
    dry = _smooth(0.45, 0.8, patch)[:, None] * 0.75
    grass = grass * (1 - dry) + GRASS_DRY[None, :] * dry
    base = grass * (1 - worn[:, None]) + DIRT[None, :] * worn[:, None]
    base = base * (1 - path[:, None]) + DIRT[None, :] * path[:, None]
    for f in plan.fields:
        m = (1.0 - _smooth(-0.2, 0.6, _sdf(x, y, f) + w * 0.5))[:, None]
        rows = 0.85 + 0.15 * np.sin((y - f.y) * (2 * np.pi / 1.9))
        base = base * (1 - m) + SOIL[None, :] * rows[:, None] * m
    cell = 1.2
    ix, iy = np.floor(x / cell), np.floor(y / cell)
    tone = 0.92 + 0.12 * ((np.sin(ix * 12.9898 + iy * 78.233) * 43758.5453) % 1.0)
    inner = np.maximum(np.abs((x / cell) % 1 - 0.5), np.abs((y / cell) % 1 - 0.5))
    mortar = 0.9 + 0.1 * _smooth(0.0, 0.04, 0.5 - inner)
    edge = np.maximum(np.abs(x), np.abs(y))
    plaza = (1.0 - _smooth(PLAZA_HALF - 0.6, PLAZA_HALF + 0.4, edge))[:, None]
    cobble = COBBLE[None, :] * (tone * mortar)[:, None]
    base = base * (1 - plaza) + cobble * plaza
    blotch = make_field(SIZE, 513, seed + 9, base_cells=90, octaves=3).sample(x, y)
    var = 0.9 + 0.2 * (grain - 0.5) + 0.22 * (blotch - 0.5)
    rgb = np.clip(base * var[:, None], 0.0, 1.0)
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    image = bpy.data.images.new("VillageGround", TEX, TEX)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def _material(image: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("VillageGround")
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


def build_ground(heights: Field2D, plan: Plan, seed: int) -> bpy.types.Object:
    image = _ground_image(plan, seed)
    return terrain.create_terrain("Terrain-col", heights, _material(image), uv_tile_m=SIZE)
