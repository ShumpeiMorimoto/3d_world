import random

import bmesh
import bpy

from your_package.bl.city_layout import CityPlan, Rect
from your_package.bl.mesh_kit import add_box
from your_package.bl.neon_signs import TUBE_STRENGTH, SignMaterials
from your_package.bl.sign_layout import COLOR_NAMES
from your_package.bl.tower_mesh import BASE_H, PARAPET_H

T = 0.28


def _ring(bm: bmesh.types.BMesh, r: Rect, z: float, mat: int) -> None:
    o = T / 2
    add_box(bm, (r.cx, r.y0 - o, z), (r.w + T, T, T), mat=mat)
    add_box(bm, (r.cx, r.y1 + o, z), (r.w + T, T, T), mat=mat)
    add_box(bm, (r.x0 - o, r.cy, z), (T, r.d, T), mat=mat)
    add_box(bm, (r.x1 + o, r.cy, z), (T, r.d, T), mat=mat)


def build_lines(
    plan: CityPlan, seed: int, mats: SignMaterials, collection: bpy.types.Collection
) -> bpy.types.Object:
    rng = random.Random(seed)
    bm = bmesh.new()
    for tower in plan.towers:
        top = tower.tiers[-1]
        _ring(bm, top.rect, top.z1 + PARAPET_H * 0.5, rng.randrange(4))
        if not tower.central:
            continue
        if len(tower.tiers) > 1:
            _ring(bm, tower.tiers[0].rect, tower.tiers[0].z1 + PARAPET_H * 0.5, rng.randrange(4))
        if len(tower.street_sides) == 2:
            r = tower.tiers[0].rect
            x = r.x0 - T / 2 if "W" in tower.street_sides else r.x1 + T / 2
            y = r.y0 - T / 2 if "S" in tower.street_sides else r.y1 + T / 2
            z1 = tower.tiers[0].z1
            add_box(bm, (x, y, (BASE_H + z1) / 2), (T, T, z1 - BASE_H), mat=rng.randrange(4))
    mesh = bpy.data.meshes.new("NeonLines")
    bm.to_mesh(mesh)
    bm.free()
    for name in COLOR_NAMES:
        mesh.materials.append(mats.glow(name, TUBE_STRENGTH, "tube"))
    obj = bpy.data.objects.new("NeonLines", mesh)
    collection.objects.link(obj)
    return obj
