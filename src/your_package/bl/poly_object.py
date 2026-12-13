import sys

import bpy
import mathutils
import numpy as np

from your_package import polyhaven
from your_package.bl import assets


def bbox(obj: bpy.types.Object) -> tuple[np.ndarray, np.ndarray]:
    co = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return co.min(axis=0), co.max(axis=0)


def import_joined(key: str, asset_id: str, res: str, max_tris: int | None) -> bpy.types.Object:
    path = polyhaven.ensure_model(asset_id, res)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for obj in meshes:
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.data.transform(world)
        obj.matrix_world = mathutils.Matrix.Identity(4)
    for obj in new:
        if obj.type != "MESH":
            bpy.data.objects.remove(obj)
    if len(meshes) > 1:
        with bpy.context.temp_override(active_object=meshes[0], selected_editable_objects=meshes):
            bpy.ops.object.join()
    obj = meshes[0]
    lo, hi = bbox(obj)
    obj.data.transform(
        mathutils.Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0))
    )
    if max_tris is not None:
        assets._decimate(obj, max_tris)
    for coll in list(obj.users_collection):
        coll.objects.unlink(obj)
    assets.templates_collection().objects.link(obj)
    obj.name = f"tpl_{key}"
    lo, hi = bbox(obj)
    size = tuple(round(float(v), 2) for v in hi - lo)
    print(f"[poly] {key} {asset_id} size={size} tris={assets.count_tris(obj)}", file=sys.stderr)
    return obj
