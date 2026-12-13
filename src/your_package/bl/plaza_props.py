import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

from .mesh_kit import add_box, add_cylinder, to_object, transform_all


def _well(bm: bmesh.types.BMesh) -> None:
    add_cylinder(bm, (0, 0, -0.3), (0, 0, 0.95), 1.05, 20, 0)
    top = max(bm.faces, key=lambda f: f.calc_center_median().z)
    res = bmesh.ops.inset_region(bm, faces=[top], thickness=0.25)
    inner = res["faces"] if res.get("faces") else [top]
    for vert in {v for f in inner for v in f.verts}:
        vert.co.z -= 0.8
    for s in (-1, 1):
        add_cylinder(bm, (s * 1.0, 0, 0.9), (s * 1.0, 0, 2.7), 0.07, 8)
    add_cylinder(bm, (-1.1, 0, 2.65), (1.1, 0, 2.65), 0.07, 8)
    add_cylinder(bm, (-0.3, 0, 2.45), (0.3, 0, 2.45), 0.05, 6)
    add_box(bm, (0, 0, 2.85), (2.6, 1.5, 0.08), (0.0, 0.18, 0.0), 1)
    add_box(bm, (0, 0, 2.85), (2.6, 1.5, 0.08), (0.0, -0.18, 0.0), 1)


def _cloth(bm: bmesh.types.BMesh, w: float, d: float, z: float, tilt: float, mat: int) -> None:
    res = bmesh.ops.create_grid(bm, x_segments=10, y_segments=8, size=1.0)
    verts = res["verts"]
    xs = [v.co.x for v in verts]
    ys = [v.co.y for v in verts]
    sx = w / (max(xs) - min(xs))
    sy = d / (max(ys) - min(ys))
    for v in verts:
        u, t = v.co.x * sx, v.co.y * sy
        sag = -0.1 * (1.0 - (2 * u / w) ** 2) * (1.0 - (2 * t / d) ** 2)
        v.co = (u, t, z + sag + t * math.tan(tilt))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat


def _stall(bm: bmesh.types.BMesh, cloth_mat: int) -> None:
    add_box(bm, (0, 0, 0.42), (2.0, 0.85, 0.08), mat=1, bevel=0.01)
    for sx in (-0.9, 0.9):
        for sy in (-0.35, 0.35):
            add_cylinder(bm, (sx, sy, 0.0), (sx, sy, 0.4), 0.04, 6)
    for sx in (-1.5, 1.5):
        add_cylinder(bm, (sx, -1.0, 0.0), (sx, -1.0, 2.5), 0.05, 8)
        add_cylinder(bm, (sx, 1.0, 0.0), (sx, 1.0, 2.2), 0.05, 8)
    _cloth(bm, 3.4, 2.3, 2.35, -math.atan(0.3 / 1.0), cloth_mat)


def build_plaza(
    name: str,
    materials: list[bpy.types.Material],
    tiles: dict[int, float],
    collection: bpy.types.Collection,
    stall_angles_deg: tuple[float, ...],
    radius: float,
) -> bpy.types.Object:
    bm = bmesh.new()
    _well(bm)
    for i, ang in enumerate(stall_angles_deg):
        stall = bmesh.new()
        _stall(stall, 2 + i % (len(materials) - 2))
        a = math.radians(ang)
        m = Matrix.Translation((radius * math.cos(a), radius * math.sin(a), 0.0)) @ Matrix.Rotation(
            a + math.pi / 2 + float(np.sin(i)) * 0.2, 4, "Z"
        )
        transform_all(stall, m)
        mesh = bpy.data.meshes.new("tmp_stall")
        stall.to_mesh(mesh)
        stall.free()
        bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
    return to_object(name, bm, materials, collection, tiles)
