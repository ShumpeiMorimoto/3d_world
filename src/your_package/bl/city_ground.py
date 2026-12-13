import bmesh
import bpy

from your_package.bl.box_uv import apply_box_uv
from your_package.bl.city_layout import SIDEWALK, CityPlan
from your_package.bl.mesh_kit import add_box

ASPHALT, WALK = 0, 1
CURB_H = 0.15
DEPTH = 0.6


def build_ground(
    plan: CityPlan,
    asphalt: bpy.types.Material,
    sidewalk: bpy.types.Material,
    collection: bpy.types.Collection,
) -> bpy.types.Object:
    bm = bmesh.new()
    add_box(
        bm,
        (0.0, 0.0, -DEPTH / 2),
        (2 * plan.extent_x, 2 * plan.extent_y, DEPTH),
        mat=ASPHALT,
    )
    for b in plan.blocks:
        r = b.rect.grow(SIDEWALK)
        add_box(
            bm,
            (r.cx, r.cy, (CURB_H - DEPTH) / 2),
            (r.w, r.d, CURB_H + DEPTH),
            mat=WALK,
        )
    apply_box_uv(bm, {ASPHALT: 7.0, WALK: 4.0})
    mesh = bpy.data.meshes.new("Ground-col")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(asphalt)
    mesh.materials.append(sidewalk)
    obj = bpy.data.objects.new("Ground-col", mesh)
    collection.objects.link(obj)
    return obj
