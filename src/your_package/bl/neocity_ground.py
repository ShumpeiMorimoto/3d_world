import bpy
import numpy as np

from your_package.bl import neocity_layout as lay
from your_package.bl.city_layout import Rect
from your_package.bl.fields import Field2D, make_field

TEX = 4096
CHUNK = 256
SIZE = lay.SIZE
BLOCK = np.array([0.74, 0.76, 0.78], dtype=np.float32)
LAWN = np.array([0.50, 0.71, 0.54], dtype=np.float32)
WALK = np.array([0.72, 0.74, 0.76], dtype=np.float32)
CURB = np.array([0.50, 0.56, 0.62], dtype=np.float32)
FRONT_BAND = np.array([0.60, 0.66, 0.66], dtype=np.float32)
SAND = np.array([0.86, 0.68, 0.48], dtype=np.float32)
SLATE = np.array([0.55, 0.62, 0.70], dtype=np.float32)
ROAD = np.array([0.40, 0.43, 0.50], dtype=np.float32)
MEDIAN = np.array([0.42, 0.64, 0.48], dtype=np.float32)
PLAZA = np.array([0.68, 0.71, 0.76], dtype=np.float32)
WATER = np.array([0.30, 0.62, 0.80], dtype=np.float32)
WHITE = np.array([0.96, 0.96, 0.97], dtype=np.float32)
YELLOW = np.array([0.95, 0.82, 0.38], dtype=np.float32)
CYAN = np.array([0.42, 0.88, 0.98], dtype=np.float32)
MAGENTA = np.array([0.95, 0.45, 0.80], dtype=np.float32)
WATER_R = 9.0
GREEN_PATCHES = (Rect(-26, -62, -17, -53), Rect(17, -62, 26, -53))
GLOW = (
    *(Rect(lay.X_W, 10.7, lay.X_E, 10.9), Rect(lay.X_W, -10.9, lay.X_E, -10.7)),
    *(Rect(cx + s * 7.6 - 0.1, 15, cx + s * 7.6 + 0.1, 56) for cx in lay.CROSS_X for s in (-1, 1)),
    *(
        Rect(cx + s * 7.6 - 0.1, -56, cx + s * 7.6 + 0.1, -15)
        for cx in lay.CROSS_X
        for s in (-1, 1)
    ),
)
Arr = np.ndarray


def _smooth(e0: float, e1: float, x: Arr) -> Arr:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _sd(x: Arr, y: Arr, r: Rect) -> Arr:
    dx = np.abs(x - (r.x0 + r.x1) / 2) - (r.x1 - r.x0) / 2
    dy = np.abs(y - (r.y0 + r.y1) / 2) - (r.y1 - r.y0) / 2
    return np.maximum(dx, dy)


def _m(x: Arr, y: Arr, r: Rect, soft: float = 0.06) -> Arr:
    return 1.0 - _smooth(-soft, soft, _sd(x, y, r))


def _lay(rgb: Arr, mask: Arr, color: Arr) -> Arr:
    return rgb * (1 - mask[..., None]) + color * mask[..., None]


def _tiles(x: Arr, y: Arr, cell: float, joint: float) -> Arr:
    fx, fy = np.abs((x / cell) % 1 - 0.5), np.abs((y / cell) % 1 - 0.5)
    return _smooth(0.5 - joint / cell, 0.5, np.maximum(fx, fy))


def _stripes(v: Arr, width: float) -> Arr:
    return (np.floor(v / width) % 2 == 0).astype(np.float32)


def _paint_roads(rgb: Arr, x: Arr, y: Arr) -> Arr:
    road = np.maximum.reduce([_m(x, y, r) for r in lay.ROADS])
    rgb = _lay(rgb, road, ROAD)
    ay = np.abs(y)
    av = _m(x, y, lay.AVENUE)
    dash = (x % 6.0 < 3.0).astype(np.float32)
    rgb = _lay(rgb, av * (np.abs(ay - 8.6) < 0.08), WHITE)
    rgb = _lay(rgb, av * (np.abs(ay - 5.9) < 0.07) * dash, WHITE)
    rgb = _lay(rgb, av * (np.abs(ay - 2.9) < 0.07), YELLOW)
    for cx in lay.CROSS_X:
        for s in (-1, 1):
            band = (np.abs(x - (cx + s * 9.1)) < 1.5) & (ay > 2.8) & (ay < 8.8)
            rgb = _lay(rgb, band * _stripes(y, 0.7), WHITE)
            stop = (np.abs(x - (cx + s * 11.9)) < 0.25) & (ay > 2.8) & (ay < 8.8)
            rgb = _lay(rgb, stop.astype(np.float32), WHITE)
        cr = (np.abs(x - cx) < 6.0) & (ay > 9.0) & (ay < 56.0)
        rgb = _lay(rgb, cr * (np.abs(x - cx) < 0.07) * (y % 6.0 < 3.0), WHITE)
        rgb = _lay(rgb, cr * (ay > 9.8) * (ay < 12.8) * _stripes(x - cx, 0.7), WHITE)
        rgb = _lay(rgb, cr * (np.abs(ay - 13.8) < 0.25), WHITE)
    return rgb


def _paint_plaza(rgb: Arr, x: Arr, y: Arr) -> Arr:
    fx, fy = lay.FOUNTAIN
    r = np.hypot(x - fx, y - fy)
    inside = _m(x, y, lay.PLAZA)
    tone = 0.94 + 0.06 * ((np.floor(x / 3.0) + np.floor(y / 3.0)) % 2)
    pave = PLAZA * (tone * (0.82 + 0.18 * _tiles(x, y, 2.0, 0.07)))[..., None]
    pave = _lay(pave, ((r > 9.7) & (r < 13.5)).astype(np.float32), pave * 0.9)
    pave = _lay(pave, ((r > 13.5) & (r < 15.8)).astype(np.float32) * _tiles(x, y, 0.8, 0.06), SLATE)
    seg = np.floor(np.arctan2(y - fy, x - fx) / (np.pi / 12)) % 2
    ring = ((r > 22.6) & (r < 24.8)).astype(np.float32)
    pave = _lay(pave, ring * (seg == 0), SAND)
    pave = _lay(pave, ring * (seg == 1), SLATE)
    for rad, col in ((16.0, CYAN), (22.0, CYAN), (19.5, MAGENTA), (28.0, CYAN)):
        pave = _lay(pave, _smooth(0.22, 0.06, np.abs(r - rad)), col)
    for g in GREEN_PATCHES:
        pave = _lay(pave, _m(x, y, g, 0.1), LAWN)
        pave = _lay(
            pave,
            _m(x, y, g, 0.1) * (1 - _m(x, y, Rect(g.x0 + 0.5, g.y0 + 0.5, g.x1 - 0.5, g.y1 - 0.5))),
            WHITE,
        )
    water = _smooth(WATER_R, WATER_R - 0.4, r)
    pave = _lay(pave, water, WATER * (0.8 + 0.3 * _smooth(0.0, WATER_R, r))[..., None])
    pave = _lay(pave, _smooth(0.45, 0.1, np.abs(r - (WATER_R + 0.35))), WHITE)
    return rgb * (1 - inside[..., None]) + pave * inside[..., None]


def _paint(x: Arr, y: Arr, noise: Arr, grain: Arr) -> Arr:
    lawn = _smooth(0.55, 0.65, noise)
    rgb = _lay(np.broadcast_to(BLOCK, x.shape + (3,)).copy(), lawn, LAWN)
    rgb *= (0.93 + 0.07 * _tiles(x, y, 2.0, 0.05))[..., None]
    walk = np.maximum.reduce([_m(x, y, r) for r in lay.WALKS])
    wt = (0.94 + 0.06 * ((np.floor(x / 1.5) + np.floor(y / 1.5)) % 2)) * (
        0.8 + 0.2 * _tiles(x, y, 1.5, 0.05)
    )
    rgb = _lay(rgb, walk, WALK * wt[..., None])
    road_sd = np.minimum.reduce([_sd(x, y, r) for r in lay.ROADS])
    edge = -np.minimum.reduce([_sd(x, y, r) for r in lay.WALKS])
    curb = walk * ((road_sd > -0.05) & (road_sd < 1.2))
    rgb = _lay(rgb, curb, CURB * (0.82 + 0.18 * _tiles(x, y, 0.6, 0.05))[..., None])
    front = walk * (edge < 0.9) * (1 - curb)
    rgb = _lay(rgb, front, FRONT_BAND * (0.9 + 0.1 * _stripes(x + y, 1.2))[..., None])
    for g in GLOW:
        rgb = _lay(rgb, _m(x, y, g, 0.03) * walk, CYAN)
    rgb = _lay(rgb, _m(x, y, lay.MEDIAN), MEDIAN)
    rgb = _paint_roads(rgb, x, y)
    rgb = _lay(rgb, _m(x, y, lay.MEDIAN), MEDIAN)
    rgb = _paint_plaza(rgb, x, y)
    return np.clip(rgb * (0.96 + 0.08 * grain)[..., None], 0.0, 1.0)


def _image(seed: int) -> bpy.types.Image:
    noise: Field2D = make_field(SIZE, 257, seed + 1, base_cells=30, octaves=3, lo=0.0, hi=1.0)
    grain: Field2D = make_field(SIZE, 1025, seed + 2, base_cells=250, octaves=2, lo=0.0, hi=1.0)
    out = np.ones((TEX, TEX, 4), dtype=np.float32)
    xs = ((np.arange(TEX) + 0.5) / TEX - 0.5) * SIZE
    for j0 in range(0, TEX, CHUNK):
        x, y = np.meshgrid(xs, xs[j0 : j0 + CHUNK])
        x, y = x.astype(np.float32), y.astype(np.float32)
        out[j0 : j0 + CHUNK, :, :3] = _paint(x, y, noise.sample(x, y), grain.sample(x, y))
    image = bpy.data.images.new("NeocityGround", TEX, TEX)
    image.pixels.foreach_set(out.ravel())
    image.pack()
    return image


def _plane(name: str, half: float, z: float, mat: bpy.types.Material) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(
        [(-half, -half, z), (half, -half, z), (half, half, z), (-half, half, z)], [], [(0, 1, 2, 3)]
    )
    uv = mesh.uv_layers.new(name="UV")
    for loop, co in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)], strict=True):
        loop.uv = co
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _material(
    image: bpy.types.Image | None, color: tuple[float, float, float]
) -> bpy.types.Material:
    mat = bpy.data.materials.new("NeocityGround" if image else "NeocityOuter")
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.9
    if image is not None:
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = image
        tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_ground(seed: int) -> None:
    _plane("Ground-col", SIZE / 2, 0.0, _material(_image(seed), (0, 0, 0)))
    _plane("Outer-col", 600.0, -0.05, _material(None, (0.74, 0.76, 0.80)))
