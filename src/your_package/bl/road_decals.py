import random

import bmesh
import bpy

from your_package.bl.facade_decals import decal_material
from your_package.bl.mesh_kit import to_object
from your_package.bl.paint_texture import asphalt_patch, manhole_rect, manhole_round, road_paint
from your_package.bl.road_paint import Mark
from your_package.bl.street_plan import CURB_H

LIFT = 0.008
BAND_U = (0.04, 0.96)
KINDS = ("paint", "patch", "manhole_round", "manhole_rect")


def road_materials() -> list[bpy.types.Material]:
    paths = (road_paint(), asphalt_patch(), manhole_round(), manhole_rect())
    return [decal_material(f"road_{k}", str(p)) for k, p in zip(KINDS, paths, strict=True)]


def _quad(bm: bmesh.types.BMesh, m: Mark, rng: random.Random) -> None:
    z = (0.0 if m.z_on_walk else -CURB_H) + LIFT
    x0, x1, y0, y1 = m.cx - m.w / 2, m.cx + m.w / 2, m.cy - m.d / 2, m.cy + m.d / 2
    face = bm.faces.new(
        [bm.verts.new(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]
    )
    face.material_index = KINDS.index(m.kind)
    layer = bm.loops.layers.uv.verify()
    if m.kind == "paint":
        long_x = m.w >= m.d
        span = min(1.0, max(m.w, m.d) / 2.5)
        v0 = rng.uniform(0.0, 1.0 - span)
        ua, ub = BAND_U
        uvs = ((ua, v0), (ub, v0), (ub, v0 + span), (ua, v0 + span))
        if long_x:
            uvs = ((ua, v0), (ua, v0 + span), (ub, v0 + span), (ub, v0))
    else:
        uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
    for loop, uv in zip(face.loops, uvs, strict=True):
        loop[layer].uv = uv


def build_road_decals(marks: list[Mark], coll: bpy.types.Collection, seed: int) -> bpy.types.Object:
    rng = random.Random(seed)
    bm = bmesh.new()
    for m in marks:
        _quad(bm, m, rng)
    bm.normal_update()
    return to_object("road_decals", bm, road_materials(), coll)
