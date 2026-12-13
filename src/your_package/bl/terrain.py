import bpy
import numpy as np

from .fields import Field2D


def create_terrain(
    name: str, heights: Field2D, material: bpy.types.Material, uv_tile_m: float
) -> bpy.types.Object:
    n = heights.res
    size = heights.size
    axis = np.linspace(-size / 2, size / 2, n)
    xs, ys = np.meshgrid(axis, axis)
    verts = np.stack([xs, ys, heights.values], axis=-1).reshape(-1, 3).astype(np.float32)

    idx = np.arange(n * n).reshape(n, n)
    a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    quads = np.stack([a, b, c, d], axis=-1).reshape(-1, 4).astype(np.int32)

    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(len(quads) * 4)
    mesh.loops.foreach_set("vertex_index", quads.ravel())
    mesh.polygons.add(len(quads))
    mesh.polygons.foreach_set("loop_start", np.arange(len(quads), dtype=np.int32) * 4)
    mesh.polygons.foreach_set("loop_total", np.full(len(quads), 4, dtype=np.int32))
    mesh.update()
    mesh.validate()

    uv = mesh.uv_layers.new(name="UVMap")
    loop_verts = quads.ravel()
    uv.uv.foreach_set("vector", (verts[loop_verts, :2] / uv_tile_m).ravel())

    mesh.shade_smooth()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
