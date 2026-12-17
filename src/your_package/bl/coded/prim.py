import math
from collections.abc import Sequence

import bmesh
from mathutils import Matrix, Vector

from your_package.bl.coded import curved
from your_package.bl.coded.check import MeshData
from your_package.bl.coded.palette import NAMES


class Kit:
    """Metres, base z=0, front faces -Y, +X right."""

    def __init__(self) -> None:
        self.bm = bmesh.new()
        self.layer = self.bm.faces.layers.int.new("c")
        self.bevels: list[float] = []
        self.segs: list[int] = []

    def _put(
        self,
        piece: bmesh.types.BMesh,
        color: str,
        matrix: Matrix,
        tiers: tuple[str, str, str] | None = None,
        split: tuple[float, float] = (0.6, 0.46),
    ) -> None:
        piece.transform(matrix)
        mapping = {v: self.bm.verts.new(v.co) for v in piece.verts}
        for face in piece.faces:
            name = color
            if tiers:
                z = face.calc_center_median().z
                if face.normal.z > split[0]:
                    name = tiers[0]
                elif face.normal.z < -0.3 or z < split[1]:
                    name = tiers[2]
                else:
                    name = tiers[1]
            new = self.bm.faces.new([mapping[v] for v in face.verts])
            new[self.layer] = NAMES.index(name)
        piece.free()

    def box(
        self,
        x: float,
        y: float,
        z0: float,
        w: float,
        d: float,
        h: float,
        color: str,
        bevel: float = 0.0,
        rz: float = 0.0,
        top: tuple[float, float] | None = None,
    ) -> None:
        piece = bmesh.new()
        bmesh.ops.create_cube(piece, size=1.0)
        for v in piece.verts:
            v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h + h / 2))
            if top and v.co.z > h / 2:
                v.co.x = v.co.x / w * top[0] if w else 0
                v.co.y = v.co.y / d * top[1] if d else 0
        bmesh.ops.remove_doubles(piece, verts=piece.verts, dist=1e-5)
        if bevel > 0:
            bevel = min(bevel, 0.4 * min(w, d, h))
            self.bevels.append(bevel)
            bmesh.ops.bevel(
                piece, geom=list(piece.edges), offset=bevel, segments=1, profile=0.5, affect="EDGES"
            )
        self._put(piece, color, Matrix.Translation((x, y, z0)) @ Matrix.Rotation(rz, 4, "Z"))

    def cyl(
        self,
        x: float,
        y: float,
        z0: float,
        r: float,
        h: float,
        color: str,
        seg: int = 10,
        r2: float | None = None,
        axis: str = "z",
        rz: float = 0.0,
    ) -> None:
        self.segs.append(seg)
        piece = bmesh.new()
        bmesh.ops.create_cone(
            piece,
            cap_ends=True,
            cap_tris=False,
            segments=seg,
            radius1=r,
            radius2=r if r2 is None else r2,
            depth=h,
        )
        piece.transform(Matrix.Translation((0, 0, h / 2)))
        piece.transform(Matrix.Rotation(math.pi / seg, 4, "Z"))
        turn = {
            "z": Matrix.Identity(4),
            "x": Matrix.Rotation(math.pi / 2, 4, "Y"),
            "y": Matrix.Rotation(-math.pi / 2, 4, "X"),
        }[axis]
        self._put(piece, color, Matrix.Translation((x, y, z0)) @ Matrix.Rotation(rz, 4, "Z") @ turn)

    def blob(
        self,
        x: float,
        y: float,
        z: float,
        rx: float,
        ry: float,
        rz: float,
        color: str,
        sub: int = 1,
    ) -> None:
        piece = bmesh.new()
        bmesh.ops.create_icosphere(piece, subdivisions=sub, radius=1.0)
        piece.transform(Matrix.Diagonal(Vector((rx, ry, rz, 1.0))))
        self._put(piece, color, Matrix.Translation((x, y, z)))

    def extrude(
        self,
        pts: list[tuple[float, float]],
        plane: str,
        a0: float,
        a1: float,
        color: str,
        rz: float = 0.0,
        at: tuple[float, float] = (0.0, 0.0),
        bevel: float = 0.0,
        steps: int = 1,
    ) -> None:
        """Polygon extruded a0..a1 along the plane normal (xz: y, yz: x, xy: z); bevel rounds it."""

        def p3(p: tuple[float, float], a: float) -> tuple[float, float, float]:
            if plane == "xz":
                return (p[0], a, p[1])
            if plane == "yz":
                return (a, p[0], p[1])
            return (p[0], p[1], a)

        piece = bmesh.new()
        front = [piece.verts.new(p3(p, a0)) for p in pts]
        back = [piece.verts.new(p3(p, a1)) for p in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            piece.faces.new([front[i], front[j], back[j], back[i]])
        piece.faces.new(front)
        piece.faces.new(back[::-1])
        bmesh.ops.recalc_face_normals(piece, faces=piece.faces)
        if bevel > 0:
            bevel = min(bevel, 0.4 * abs(a1 - a0))
            self.bevels.append(bevel)
            curved.round_edges(piece, bevel, steps)
        self._put(piece, color, Matrix.Translation((at[0], at[1], 0)) @ Matrix.Rotation(rz, 4, "Z"))

    def loft(
        self,
        rings: Sequence[Sequence[tuple[float, float]]],
        stations: Sequence[float],
        color: str,
        axis: str = "y",
        caps: bool = True,
        tiers: tuple[str, str, str] | None = None,
        split: tuple[float, float] = (0.6, 0.46),
    ) -> None:
        """Solid through rings at stations along axis (y: ring is (x, z)); tiers = light/mid/dark
        by face normal z > split[0] / centre z < split[1]."""
        piece = curved.rings_solid(curved.loft_rings(rings, stations, axis), caps)
        self._put(piece, color, Matrix.Identity(4), tiers, split)

    def tube(
        self,
        path: Sequence[tuple[float, float, float]],
        radius: float | Sequence[float],
        color: str,
        seg: int = 8,
        curve: int = 0,
    ) -> None:
        """Tube along a path; radius per point or one value; curve = spline points per span."""
        radii = [radius] * len(path) if isinstance(radius, int | float) else list(radius)
        self.segs.append(seg)
        piece = curved.rings_solid(curved.tube_rings(path, radii, seg, curve))
        self._put(piece, color, Matrix.Identity(4))

    def lathe(
        self,
        profile: Sequence[tuple[float, float]],
        color: str,
        seg: int = 12,
        axis: str = "z",
        at: tuple[float, float, float] = (0.0, 0.0, 0.0),
        rz: float = 0.0,
    ) -> None:
        """Profile (radius, height) revolved about the axis through at."""
        self.segs.append(seg)
        turn = {
            "z": Matrix.Identity(4),
            "x": Matrix.Rotation(math.pi / 2, 4, "Y"),
            "y": Matrix.Rotation(-math.pi / 2, 4, "X"),
        }[axis]
        piece = curved.rings_solid(curved.lathe_rings(profile, seg))
        self._put(piece, color, Matrix.Translation(at) @ Matrix.Rotation(rz, 4, "Z") @ turn)

    def hull(
        self,
        points: list[tuple[float, float, float]],
        light: str,
        mid: str,
        dark: str,
        at: tuple[float, float, float] = (0.0, 0.0, 0.0),
        rz: float = 0.0,
        split: tuple[float, float] = (0.62, 0.1),
    ) -> None:
        """Convex hull; face colour by normal z: > split[0] light, < split[1] dark, else mid."""
        piece = bmesh.new()
        for p in points:
            piece.verts.new(p)
        res = bmesh.ops.convex_hull(piece, input=list(piece.verts))
        drop = {
            v
            for v in res["geom_interior"] + res["geom_unused"]
            if isinstance(v, bmesh.types.BMVert)
        }
        bmesh.ops.delete(piece, geom=list(drop), context="VERTS")
        bmesh.ops.recalc_face_normals(piece, faces=piece.faces)
        mapping = {v: self.bm.verts.new(v.co) for v in piece.verts}
        matrix = Matrix.Translation(at) @ Matrix.Rotation(rz, 4, "Z")
        for v in mapping.values():
            v.co = matrix @ v.co
        for face in piece.faces:
            nz = (matrix.to_3x3() @ face.normal).z
            name = light if nz > split[0] else dark if nz < split[1] else mid
            new = self.bm.faces.new([mapping[v] for v in face.verts])
            new[self.layer] = NAMES.index(name)
        piece.free()

    def mesh_data(self) -> MeshData:
        bm = self.bm.copy()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.verts.index_update()
        layer = bm.faces.layers.int["c"]
        data = MeshData(
            verts=[(v.co.x, v.co.y, v.co.z) for v in bm.verts],
            tris=[(f.verts[0].index, f.verts[1].index, f.verts[2].index) for f in bm.faces],
            colors=[f[layer] for f in bm.faces],
            bevels=list(self.bevels),
            segs=list(self.segs),
        )
        bm.free()
        return data
