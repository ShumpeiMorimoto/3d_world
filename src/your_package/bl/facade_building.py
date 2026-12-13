import bmesh
import bpy

from your_package.bl import facade_build, facade_decals, facade_roof, facade_signs
from your_package.bl.facade_block import BuildingSpec, faces
from your_package.bl.facade_materials import build_facade_materials
from your_package.bl.facade_stains import plan_stains
from your_package.bl.mesh_kit import add_box
from your_package.bl.shop_signs import plan_signs


def _collision_box(spec: BuildingSpec, coll: bpy.types.Collection) -> None:
    bm = bmesh.new()
    add_box(
        bm,
        ((spec.x0 + spec.x1) / 2, spec.depth / 2, spec.top / 2),
        (spec.width, spec.depth, spec.top),
    )
    name = f"{spec.name}-colonly"
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.hide_render = True
    coll.objects.link(obj)


def build_building(spec: BuildingSpec, coll: bpy.types.Collection, seed: int) -> None:
    mats = build_facade_materials(spec.style)
    for i, face in enumerate(faces(spec)):
        placement = (face.origin, face.rot_deg)
        facade_build.build_face(
            face.plan, placement, mats, coll, seed + i, face.corner, f"{spec.name}_"
        )
        stains = plan_stains(face.plan, seed + i)
        facade_decals.build_stains(f"{spec.name}_{face.plan.name}", stains, placement, coll)
        signs = plan_signs(face.plan, seed + i)
        facade_signs.build_signs(f"{spec.name}_{face.plan.name}", signs, placement, coll)
    facade_roof.build_roof(spec, mats, coll)
    _collision_box(spec, coll)
