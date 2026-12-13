import bmesh
import bpy

from your_package.bl.facade_block import BuildingSpec
from your_package.bl.facade_grid import eave_z
from your_package.bl.facade_materials import F_COUNTER, FacadeMaterials
from your_package.bl.mesh_kit import add_box, to_object

ROOF_T = 0.25


def build_roof(
    spec: BuildingSpec, mats: FacadeMaterials, collection: bpy.types.Collection
) -> bpy.types.Object:
    bm = bmesh.new()
    add_box(
        bm,
        ((spec.x0 + spec.x1) / 2, spec.depth / 2, eave_z(spec.floors) - ROOF_T / 2),
        (spec.width, spec.depth, ROOF_T),
        mat=F_COUNTER,
    )
    return to_object(f"{spec.name}_roof", bm, mats.facade, collection)
