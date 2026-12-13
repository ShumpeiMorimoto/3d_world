import math
from collections.abc import Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from .box_uv import apply_box_uv

Vec3 = tuple[float, float, float]


def add_box(
    bm: bmesh.types.BMesh,
    center: Vec3,
    size: Vec3,
    rot: Vec3 = (0.0, 0.0, 0.0),
    mat: int = 0,
    bevel: float = 0.0,
) -> None:
    verts = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    m = (
        Matrix.Translation(center)
        @ Euler(rot).to_matrix().to_4x4()
        @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    )
    bmesh.ops.transform(bm, matrix=m, verts=verts)
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat
    if bevel > 0.0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect="EDGES")


def add_cylinder(
    bm: bmesh.types.BMesh,
    start: Vec3,
    end: Vec3,
    radius: float,
    segments: int = 10,
    mat: int = 1,
    radius_end: float | None = None,
) -> None:
    a, b = Vector(start), Vector(end)
    d = b - a
    verts = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius if radius_end is None else radius_end,
        depth=d.length,
    )["verts"]
    m = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=m, verts=verts)
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat


def carve(
    body: bmesh.types.BMesh, cutter: bmesh.types.BMesh, bevel_width: float = 0.0
) -> bmesh.types.BMesh:
    scene_coll = bpy.context.scene.collection
    body_mesh = bpy.data.meshes.new("carve_body")
    body.to_mesh(body_mesh)
    cut_mesh = bpy.data.meshes.new("carve_cut")
    cutter.to_mesh(cut_mesh)
    body_obj = bpy.data.objects.new("carve_body", body_mesh)
    cut_obj = bpy.data.objects.new("carve_cut", cut_mesh)
    scene_coll.objects.link(body_obj)
    scene_coll.objects.link(cut_obj)
    if bevel_width > 0.0:
        bev = body_obj.modifiers.new("bevel", "BEVEL")
        bev.width = bevel_width
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(35)
    boo = body_obj.modifiers.new("cut", "BOOLEAN")
    boo.operation = "DIFFERENCE"
    boo.operand_type = "OBJECT"
    boo.object = cut_obj
    boo.solver = "EXACT"
    boo.use_self = True
    bpy.context.view_layer.update()
    evaluated = bpy.data.meshes.new_from_object(
        body_obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    )
    result = bmesh.new()
    result.from_mesh(evaluated)
    for obj in (body_obj, cut_obj):
        bpy.data.objects.remove(obj)
    for mesh in (body_mesh, cut_mesh, evaluated):
        bpy.data.meshes.remove(mesh)
    return result


def transform_all(bm: bmesh.types.BMesh, matrix: Matrix) -> None:
    bmesh.ops.transform(bm, matrix=matrix, verts=list(bm.verts))


def to_object(
    name: str,
    bm: bmesh.types.BMesh,
    materials: Sequence[bpy.types.Material],
    collection: bpy.types.Collection,
    tile_m: dict[int, float] | None = None,
    uv_offset: tuple[float, float] = (0.0, 0.0),
) -> bpy.types.Object:
    if tile_m is not None:
        apply_box_uv(bm, tile_m, uv_offset)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for mat in materials:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj
