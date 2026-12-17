import math

import bpy

from your_package.bl.snowv_ropeway import Point

RADIUS = 0.05
COLOR = (0.05, 0.05, 0.06, 1.0)


def _ring(p: Point, d: Point) -> list[Point]:
    ln = math.sqrt(sum(c * c for c in d))
    d = (d[0] / ln, d[1] / ln, d[2] / ln)
    ref = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
    a = (
        d[1] * ref[2] - d[2] * ref[1],
        d[2] * ref[0] - d[0] * ref[2],
        d[0] * ref[1] - d[1] * ref[0],
    )
    la = math.sqrt(sum(c * c for c in a))
    a = (a[0] / la, a[1] / la, a[2] / la)
    b = (d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0])
    out: list[Point] = []
    for sa, sb in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        out.append(tuple(p[i] + RADIUS * (sa * a[i] + sb * b[i]) for i in range(3)))  # type: ignore[arg-type]
    return out


def build_cables(lines: list[list[Point]]) -> bpy.types.Object:
    verts: list[Point] = []
    faces: list[tuple[int, ...]] = []
    for pts in lines:
        for p0, p1 in zip(pts, pts[1:], strict=False):
            d = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
            base = len(verts)
            verts += _ring(p0, d) + _ring(p1, d)
            for k in range(4):
                n = (k + 1) % 4
                faces.append((base + k, base + n, base + 4 + n, base + 4 + k))
            faces.append((base + 3, base + 2, base + 1, base))
            faces.append((base + 4, base + 5, base + 6, base + 7))
    mesh = bpy.data.meshes.new("Cable")
    mesh.from_pydata(verts, [], faces)
    mat = bpy.data.materials.new("CableDark")
    tree = mat.node_tree
    assert tree is not None
    tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = COLOR
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("Cable", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
