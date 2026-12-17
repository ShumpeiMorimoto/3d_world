import math
from collections.abc import Sequence

import bmesh
import bpy
from mathutils import Matrix

from .mesh_kit import add_box, to_object, transform_all
from .simple_materials import plain_material
from .town_shopfront import Shopfront

COLORS = (
    (0.78, 0.16, 0.14),
    (0.08, 0.52, 0.52),
    (0.92, 0.66, 0.12),
    (0.16, 0.3, 0.72),
    (0.18, 0.56, 0.26),
    (0.95, 0.45, 0.12),
)
CREAM, GLOW, POST = len(COLORS), len(COLORS) + 1, len(COLORS) + 2
Z0, DEPTH, DROP = 3.1, 1.7, 0.6


def _one(f: Shopfront) -> bmesh.types.BMesh:
    bm = bmesh.new()
    tilt = -math.atan(DROP / DEPTH)
    length = math.hypot(DEPTH, DROP)
    mid = (0.0, DEPTH / 2, Z0 - DROP / 2)
    add_box(bm, mid, (f.width, length, 0.12), (tilt, 0, 0), mat=f.awning)
    for i in range(int(f.width // 0.8)):
        if i % 2 == 0:
            continue
        x = (i - f.width // 0.8 / 2 + 0.5) * 0.8
        add_box(bm, (x, mid[1], mid[2] + 0.05), (0.4, length, 0.06), (tilt, 0, 0), mat=CREAM)
    add_box(bm, (0, DEPTH, Z0 - DROP - 0.15), (f.width, 0.1, 0.4), mat=f.awning)
    for sx in (-1, 1):
        add_box(
            bm,
            (sx * (f.width / 2 - 0.1), DEPTH - 0.05, (Z0 - DROP) / 2),
            (0.12, 0.12, Z0 - DROP),
            mat=POST,
        )
    sw = f.width * 0.8
    add_box(bm, (0, 0.12, Z0 + 0.95), (sw, 0.24, 0.9), mat=f.sign)
    add_box(bm, (0, 0.26, Z0 + 0.95), (sw * 0.7, 0.06, 0.18), mat=CREAM)
    add_box(bm, (-sw * 0.38, 0.26, Z0 + 0.95), (0.4, 0.06, 0.4), mat=CREAM)
    if f.panes:
        for sx in (-1, 1):
            add_box(bm, (sx * (f.width / 2 + 1.7), 0.05, 1.6), (2.0, 0.08, 2.2), mat=GLOW)
    return bm


def build_shopfronts(
    items: Sequence[Shopfront], coll: bpy.types.Collection, z: float
) -> bpy.types.Object:
    mats = [plain_material(f"shop_{i}", c, 0.8) for i, c in enumerate(COLORS)]
    mats.append(plain_material("shop_cream", (0.95, 0.9, 0.75), 0.9))
    mats.append(plain_material("shop_glow", (1.0, 0.93, 0.7), 0.6))
    mats.append(plain_material("shop_post", (0.3, 0.3, 0.34), 0.8))
    total = bmesh.new()
    for f in items:
        bm = _one(f)
        m = Matrix.Translation((f.x, f.y, z)) @ Matrix.Rotation(
            math.radians(f.face_deg - 90.0), 4, "Z"
        )
        transform_all(bm, m)
        tmp = bpy.data.meshes.new("tmp_shop")
        bm.to_mesh(tmp)
        bm.free()
        total.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    return to_object("Shopfronts", total, mats, coll)
