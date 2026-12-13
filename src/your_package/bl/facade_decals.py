import bmesh
import bpy

from your_package.bl.facade_prims import to_world
from your_package.bl.facade_stains import TILES, Stain
from your_package.bl.mesh_kit import to_object
from your_package.bl.stain_texture import stain_atlas

TILE_M = 1.6
HALF = 0.5
MARGIN = 0.01
STAIN_NAMES = ("stain_light", "stain_strong")


def decal_material(name: str, path: str) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Linear"
    tex.extension = "CLIP"
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Roughness"].default_value = 0.92
    mat.surface_render_method = "BLENDED"
    return mat


def stain_materials() -> list[bpy.types.Material]:
    return [
        decal_material(name, str(stain_atlas(strong)))
        for name, strong in zip(STAIN_NAMES, (False, True), strict=True)
    ]


def _uv_rect(s: Stain) -> tuple[float, float, float, float]:
    ty, tx = divmod(s.tile % TILES, 2)
    span_u = min(HALF - 2 * MARGIN, (s.u1 - s.u0) / TILE_M * HALF)
    span_v = HALF - 2 * MARGIN
    u0 = tx * HALF + MARGIN + s.u_frac * (HALF - 2 * MARGIN - span_u)
    top = (ty + 1) * HALF - MARGIN
    return u0, u0 + span_u, top - span_v, top


def _quad(bm: bmesh.types.BMesh, s: Stain) -> None:
    y = -s.n
    verts = [
        bm.verts.new(p)
        for p in ((s.u0, y, s.v0), (s.u1, y, s.v0), (s.u1, y, s.v1), (s.u0, y, s.v1))
    ]
    face = bm.faces.new(verts)
    face.material_index = int(s.strong)
    layer = bm.loops.layers.uv.verify()
    ua, ub, va, vb = _uv_rect(s)
    if s.flip:
        va, vb = vb, va
    for loop, uv in zip(face.loops, ((ua, va), (ub, va), (ub, vb), (ua, vb)), strict=True):
        loop[layer].uv = uv


def build_stains(
    plan_name: str,
    stains: list[Stain],
    placement: tuple[tuple[float, float, float], float],
    coll: bpy.types.Collection,
) -> bpy.types.Object | None:
    if not stains:
        return None
    bm = bmesh.new()
    for s in stains:
        _quad(bm, s)
    to_world(bm, placement[0], placement[1])
    bm.normal_update()
    return to_object(f"{plan_name}_stains", bm, stain_materials(), coll)
