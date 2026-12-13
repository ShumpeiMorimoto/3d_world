import bpy
import numpy as np


def scene_stats() -> dict[str, int]:
    tri_cache: dict[str, int] = {}
    objects = 0
    tris = 0
    for obj in bpy.context.view_layer.objects:
        if obj.type != "MESH":
            continue
        objects += 1
        name = obj.data.name
        if name not in tri_cache:
            totals = np.empty(len(obj.data.polygons), dtype=np.int32)
            obj.data.polygons.foreach_get("loop_total", totals)
            tri_cache[name] = int((totals - 2).sum())
        tris += tri_cache[name]
    return {"objects": objects, "unique_meshes": len(tri_cache), "triangles": tris}
