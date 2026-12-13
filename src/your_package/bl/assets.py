import sys
from dataclasses import dataclass

import bpy
import mathutils
import numpy as np

from your_package import polyhaven

TEMPLATES = "Templates"


@dataclass
class ModelAsset:
    key: str
    asset_id: str
    obj: bpy.types.Object
    radius: float
    height: float
    tris: int


def templates_collection() -> bpy.types.Collection:
    coll = bpy.data.collections.get(TEMPLATES)
    if coll is None:
        coll = bpy.data.collections.new(TEMPLATES)
        bpy.context.scene.collection.children.link(coll)
        bpy.context.view_layer.layer_collection.children[TEMPLATES].exclude = True
    return coll


def _bake_and_center(obj: bpy.types.Object) -> None:
    world = obj.matrix_world.copy()
    obj.parent = None
    obj.data.transform(world)
    obj.matrix_world = mathutils.Matrix.Identity(4)
    co = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    cx, cy = (co[:, 0].min() + co[:, 0].max()) / 2, (co[:, 1].min() + co[:, 1].max()) / 2
    obj.data.transform(mathutils.Matrix.Translation((-cx, -cy, 0.0)))


def _decimate(obj: bpy.types.Object, max_tris: int) -> None:
    tris = count_tris(obj)
    if tris <= max_tris:
        return
    mod = obj.modifiers.new("decimate", "DECIMATE")
    mod.ratio = max_tris / tris
    depsgraph = bpy.context.evaluated_depsgraph_get()
    new_mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph))
    obj.modifiers.remove(mod)
    old = obj.data
    obj.data = new_mesh
    bpy.data.meshes.remove(old)
    new_mesh.name = obj.name


def count_tris(obj: bpy.types.Object) -> int:
    mesh = obj.data
    totals = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("loop_total", totals)
    return int((totals - 2).sum())


def import_model(
    key: str, asset_id: str, res: str = "1k", max_tris: int | None = None
) -> list[ModelAsset]:
    path = polyhaven.ensure_model(asset_id, res)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    new_objs = [o for o in bpy.data.objects if o not in before]
    variants: list[ModelAsset] = []
    for obj in new_objs:
        if obj.type != "MESH":
            continue
        _bake_and_center(obj)
        if max_tris is not None:
            _decimate(obj, max_tris)
        for coll in list(obj.users_collection):
            coll.objects.unlink(obj)
        templates_collection().objects.link(obj)
        co = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
        obj.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        size = co.max(axis=0) - co.min(axis=0)
        obj.name = f"{key}_{len(variants)}"
        variants.append(
            ModelAsset(
                key,
                asset_id,
                obj,
                float(max(size[0], size[1]) / 2),
                float(size[2]),
                count_tris(obj),
            )
        )
    for obj in new_objs:
        if obj.type != "MESH":
            bpy.data.objects.remove(obj)
    sizes = [(round(v.radius * 2, 1), round(v.height, 1), v.tris) for v in variants]
    print(f"[asset] {key} ({asset_id}) variants(w,h,tris)={sizes}", file=sys.stderr)
    return variants
