import math
from collections.abc import Callable

import bpy
import numpy as np

from your_package.bl import jungr_pave

LIFT = 0.04
STEP = 2.0


def _material(name: str, rgb: np.ndarray) -> bpy.types.Material:
    h, w = rgb.shape[:2]
    rgba = np.concatenate([rgb, np.ones((h, w, 1))], axis=2).astype(np.float32)
    image = bpy.data.images.new(name, w, h)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_patch(
    name: str,
    cx: float,
    cy: float,
    w: float,
    d: float,
    height: Callable[[float, float], float],
    seed: int,
) -> bpy.types.Object:
    m = jungr_pave.MARGIN
    tw, td = w + 2 * m, d + 2 * m
    nx, ny = max(1, math.ceil(tw / STEP)), max(1, math.ceil(td / STEP))
    verts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = cx - tw / 2 + tw * i / nx, cy - td / 2 + td * j / ny
            verts.append((x, y, height(x, y) + LIFT))
    faces = [
        (j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
        for j in range(ny)
        for i in range(nx)
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            x, y, _ = verts[mesh.loops[li].vertex_index]
            uv.data[li].uv = ((x - (cx - tw / 2)) / tw, (y - (cy - td / 2)) / td)
    mesh.materials.append(_material(name, jungr_pave.pave_image(w, d, seed)))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
