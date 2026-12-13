import math

import bmesh
import bpy

BEVEL_W = 0.012


def cut_and_bevel(
    wall: bmesh.types.BMesh, cutters: bmesh.types.BMesh, width: float = BEVEL_W
) -> bmesh.types.BMesh:
    scene_coll = bpy.context.scene.collection
    wall_mesh = bpy.data.meshes.new("wall_body")
    wall.to_mesh(wall_mesh)
    wall_obj = bpy.data.objects.new("wall_body", wall_mesh)
    scene_coll.objects.link(wall_obj)
    cut_obj = None
    if cutters.verts:
        cut_mesh = bpy.data.meshes.new("wall_cut")
        cutters.to_mesh(cut_mesh)
        cut_obj = bpy.data.objects.new("wall_cut", cut_mesh)
        scene_coll.objects.link(cut_obj)
        boo = wall_obj.modifiers.new("cut", "BOOLEAN")
        boo.operation = "DIFFERENCE"
        boo.operand_type = "OBJECT"
        boo.object = cut_obj
        boo.solver = "EXACT"
        boo.use_self = True
    bev = wall_obj.modifiers.new("bevel", "BEVEL")
    bev.width = width
    bev.segments = 2
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(35)
    bpy.context.view_layer.update()
    evaluated = bpy.data.meshes.new_from_object(
        wall_obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    )
    result = bmesh.new()
    result.from_mesh(evaluated)
    bpy.data.objects.remove(wall_obj)
    bpy.data.meshes.remove(wall_mesh)
    if cut_obj is not None:
        mesh = cut_obj.data
        bpy.data.objects.remove(cut_obj)
        bpy.data.meshes.remove(mesh)
    bpy.data.meshes.remove(evaluated)
    return result
