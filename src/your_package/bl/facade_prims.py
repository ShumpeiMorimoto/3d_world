import math

import bmesh
from mathutils import Matrix, Vector

Range = tuple[float, float]
SHARP_DEG = 50.0


class Shell:
    def __init__(self) -> None:
        self.bm = bmesh.new()

    def box(self, u: Range, n: Range, v: Range, mat: int, bevel: float = 0.0) -> None:
        size = (u[1] - u[0], n[1] - n[0], v[1] - v[0])
        assert min(size) > 0.0, (u, n, v)
        verts = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        center = ((u[0] + u[1]) / 2, -(n[0] + n[1]) / 2, (v[0] + v[1]) / 2)
        m = Matrix.Translation(center) @ Matrix.Diagonal((*size, 1.0))
        bmesh.ops.transform(self.bm, matrix=m, verts=verts)
        for f in {f for vert in verts for f in vert.link_faces}:
            f.material_index = mat
        width = min(bevel, 0.45 * min(size))
        if width > 0.0:
            edges = list({e for vert in verts for e in vert.link_edges})
            bmesh.ops.bevel(
                self.bm, geom=edges, offset=width, segments=2, affect="EDGES", profile=0.5
            )

    def bar(self, a: Vector, b: Vector, radius: float, mat: int) -> None:
        d = b - a
        verts = bmesh.ops.create_cone(
            self.bm,
            cap_ends=True,
            cap_tris=False,
            segments=10,
            radius1=radius,
            radius2=radius,
            depth=d.length,
        )["verts"]
        m = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.transform(self.bm, matrix=m, verts=verts)
        for f in {f for vert in verts for f in vert.link_faces}:
            f.material_index = mat


def smooth_by_angle(bm: bmesh.types.BMesh, sharp_deg: float = SHARP_DEG) -> None:
    limit = math.radians(sharp_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) != 2 or e.calc_face_angle(0.0) < limit


def to_world(bm: bmesh.types.BMesh, origin: tuple[float, float, float], rot_z_deg: float) -> None:
    m = Matrix.Translation(origin) @ Matrix.Rotation(math.radians(rot_z_deg), 4, "Z")
    bmesh.ops.transform(bm, matrix=m, verts=list(bm.verts))
