import bpy
import numpy as np

from . import terrain, wafuu_terrain, water_surface
from .fields import Field2D, make_field
from .wafuu_plan import Plan

SIZE = 320.0
RES = 321
TEX = 2048
GRASS_A = np.array([0.30, 0.54, 0.20])
GRASS_B = np.array([0.60, 0.76, 0.32])
MOSS = np.array([0.34, 0.50, 0.24])
DIRT = np.array([0.64, 0.48, 0.32])
GRAVEL = np.array([0.64, 0.60, 0.50])
STONE = np.array([0.62, 0.60, 0.56])
WATER = np.array([0.34, 0.56, 0.62])
MUD = np.array([0.40, 0.34, 0.26])


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def make_heights(seed: int) -> Field2D:
    axis = (np.arange(RES) / (RES - 1) - 0.5) * SIZE
    base = np.array([[wafuu_terrain.height(x, y) for x in axis] for y in axis])
    noise = make_field(SIZE, RES, seed, base_cells=14, octaves=3, lo=-1.0, hi=1.0)
    xs, ys = np.meshgrid(axis, axis)
    x0, x1, y0, y1 = wafuu_terrain.CORE
    d = np.hypot(
        np.maximum.reduce([x0 - xs, xs - x1, 0 * xs]), np.maximum.reduce([y0 - ys, ys - y1, 0 * ys])
    )
    return Field2D(base + noise.values * 3.0 * _smooth(6.0, 40.0, d), SIZE)


def _rect(x: np.ndarray, y: np.ndarray, cx: float, cy: float, w: float, d: float) -> np.ndarray:
    return np.maximum(np.abs(x - cx) - w / 2, np.abs(y - cy) - d / 2)


def _ground_image(plan: Plan, seed: int) -> bpy.types.Image:
    u = (np.arange(TEX) + 0.5) / TEX
    world = ((u + 0.5) % 1.0 - 0.5) * SIZE
    x, y = np.meshgrid(world, world)
    x, y = x.ravel(), y.ravel()
    wob = make_field(SIZE, 257, seed + 3, base_cells=40, octaves=2, lo=-0.5, hi=0.5).sample(x, y)
    macro = _smooth(
        0.25, 0.75, make_field(SIZE, 129, seed + 5, base_cells=9, octaves=3).sample(x, y)
    )
    grain = make_field(SIZE, TEX, seed + 6, base_cells=300, octaves=2).values.ravel()
    blotch = make_field(SIZE, 513, seed + 9, base_cells=90, octaves=3).sample(x, y)
    x0, x1, y0, y1 = wafuu_terrain.CORE
    dcore = np.hypot(
        np.maximum.reduce([x0 - x, x - x1, 0 * x]), np.maximum.reduce([y0 - y, y - y1, 0 * y])
    )
    grass = GRASS_A[None, :] * (1 - macro[:, None]) + GRASS_B[None, :] * macro[:, None]
    moss = np.clip(_smooth(0.45, 0.8, blotch) * 0.6 + _smooth(6.0, 40.0, dcore) * 0.5, 0, 1)[
        :, None
    ]
    base = grass * (1 - moss) + MOSS[None, :] * moss
    houses = (
        np.minimum.reduce(
            [
                _rect(x, y, h.x, h.y, h.box.w + 1.0, h.box.d + 1.0)
                if h.rot_deg % 180 == 0
                else _rect(x, y, h.x, h.y, h.box.d + 1.0, h.box.w + 1.0)
                for h in plan.buildings
            ]
        )
        + wob * 2
    )
    worn = (1.0 - _smooth(0.0, 3.0, houses))[:, None] * 0.6
    base = base * (1 - worn) + DIRT[None, :] * worn
    street = _rect(x, y, -16.0, 0.0, 72.0, 5.6) + wob
    approach = _rect(x, y, 34.0, 0.0, 16.0, 4.4) + wob
    road = np.minimum(street, approach)
    path = (1.0 - _smooth(-0.3, 0.8, road))[:, None]
    base = base * (1 - path) + DIRT[None, :] * path
    yard = _rect(x, y, -36.5, -15.5, 15.4, 13.0) + wob * 0.5
    ym = (1.0 - _smooth(-0.3, 0.6, yard))[:, None]
    base = base * (1 - ym) + (DIRT * 1.12)[None, :] * ym
    plateau = _rect(x, y, 65.5, 0.0, 44.0, 36.0) + wob
    pm = (1.0 - _smooth(-0.3, 1.2, plateau))[:, None]
    gravel = GRAVEL[None, :] * (0.94 + 0.1 * (grain - 0.5))[:, None]
    base = base * (1 - pm * 0.85) + gravel * pm * 0.85
    cell = 0.9
    ix, iy = np.floor(x / cell), np.floor(y / cell)
    tone = 0.9 + 0.14 * ((np.sin(ix * 12.9898 + iy * 78.233) * 43758.5453) % 1.0)
    inner = np.maximum(np.abs((x / cell) % 1 - 0.5), np.abs((y / cell) % 1 - 0.5))
    tile = (tone * (0.88 + 0.12 * _smooth(0.0, 0.05, 0.5 - inner)))[:, None]
    walk = _rect(x, y, 56.0, 0.0, 24.0, 4.4) + wob * 0.4
    wm = (1.0 - _smooth(-0.2, 0.5, walk))[:, None]
    base = base * (1 - wm) + STONE[None, :] * tile * wm
    apron = _rect(x, y, 68.0, 0.0, 6.0, 14.0)
    am = (1.0 - _smooth(-0.2, 0.5, apron))[:, None]
    base = base * (1 - am) + STONE[None, :] * tile * am
    rx = np.abs(x - wafuu_terrain.RIVER_X) + wob * 0.4
    river_on = 1.0 - _smooth(0.0, 6.0, dcore)
    half = wafuu_terrain.RIVER_HALF
    bank = (1.0 - _smooth(half, half + 1.4, rx)) * river_on
    base = base * (1 - bank[:, None]) + MUD[None, :] * bank[:, None]
    water = (1.0 - _smooth(half - 0.3, half + 0.3, rx)) * river_on
    shade = 0.85 + 0.3 * _smooth(0.0, half, rx)
    base = base * (1 - water[:, None]) + (WATER[None, :] * shade[:, None]) * water[:, None]
    var = 0.92 + 0.18 * (grain - 0.5) + 0.2 * (blotch - 0.5)
    rgb = np.clip(base * var[:, None], 0.0, 1.0)
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1).astype(np.float32)
    image = bpy.data.images.new("WafuuGround", TEX, TEX)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def _material(image: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("WafuuGround")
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
    return terrain.create_terrain(
        "Terrain-col", heights, _material(_ground_image(plan, seed)), uv_tile_m=SIZE
    )


def build_water() -> bpy.types.Object:
    return water_surface.build_river(
        "Water",
        wafuu_terrain.RIVER_X,
        wafuu_terrain.RIVER_HALF + wafuu_terrain.BANK,
        -34.0,
        34.0,
        wafuu_terrain.WATER_Z,
    )
