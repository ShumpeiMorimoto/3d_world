import contextlib
import math
from collections.abc import Sequence

import bmesh
from mathutils import Vector

P2 = tuple[float, float]
P3 = tuple[float, float, float]
KEY_SCALE = 1e5


def rings_solid(rings: Sequence[Sequence[Vector]], caps: bool = True) -> bmesh.types.BMesh:
    piece = bmesh.new()
    cache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def vert(p: Vector) -> bmesh.types.BMVert:
        key = (round(p.x * KEY_SCALE), round(p.y * KEY_SCALE), round(p.z * KEY_SCALE))
        if key not in cache:
            cache[key] = piece.verts.new(p)
        return cache[key]

    def face(vs: list[bmesh.types.BMVert]) -> None:
        loop = [v for i, v in enumerate(vs) if v is not vs[i - 1]]
        if len(loop) < 3 or len(set(loop)) != len(loop):
            return
        with contextlib.suppress(ValueError):
            piece.faces.new(loop)

    grid = [[vert(p) for p in ring] for ring in rings]
    for a, b in zip(grid, grid[1:], strict=False):
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            face([a[i], a[j], b[j], b[i]])
    if caps:
        face(grid[0])
        face(grid[-1][::-1])
    bmesh.ops.recalc_face_normals(piece, faces=piece.faces)
    return piece


def loft_rings(
    rings: Sequence[Sequence[P2]], stations: Sequence[float], axis: str
) -> list[list[Vector]]:
    def at(p: P2, s: float) -> Vector:
        if axis == "y":
            return Vector((p[0], s, p[1]))
        if axis == "x":
            return Vector((s, p[0], p[1]))
        return Vector((p[0], p[1], s))

    return [[at(p, s) for p in ring] for ring, s in zip(rings, stations, strict=True)]


def _catmull(pts: list[Vector], radii: list[float], steps: int) -> tuple[list[Vector], list[float]]:
    out: list[Vector] = []
    out_r: list[float] = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for s in range(steps + 1):
            t = s / (steps + 1)
            t2, t3 = t * t, t * t * t
            out.append(
                0.5
                * (
                    2 * p1
                    + (p2 - p0) * t
                    + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                    + (3 * p1 - p0 - 3 * p2 + p3) * t3
                )
            )
            out_r.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    out.append(pts[-1].copy())
    out_r.append(radii[-1])
    return out, out_r


def tube_rings(
    path: Sequence[P3], radii: Sequence[float], seg: int, curve: int
) -> list[list[Vector]]:
    pts = [Vector(p) for p in path]
    rad = list(radii)
    if curve:
        pts, rad = _catmull(pts, rad, curve)
    n = len(pts)
    tans = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((0, 1, 0))
    u = (ref - tans[0] * ref.dot(tans[0])).normalized()
    rings: list[list[Vector]] = []
    for i in range(n):
        t = tans[i]
        if i:
            u = tans[i - 1].rotation_difference(t) @ u
            u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        miter = 1.0
        if 0 < i < n - 1:
            miter = 1 / max(0.5, (pts[i] - pts[i - 1]).normalized().dot(t))
        r = rad[i] * miter
        rings.append(
            [
                pts[i] + (u * math.cos(a) + w * math.sin(a)) * r
                for a in (2 * math.pi * k / seg for k in range(seg))
            ]
        )
    return rings


def lathe_rings(profile: Sequence[P2], seg: int) -> list[list[Vector]]:
    off = math.pi / seg
    return [
        [
            Vector(
                (
                    r * math.cos(off + 2 * math.pi * k / seg),
                    r * math.sin(off + 2 * math.pi * k / seg),
                    z,
                )
            )
            for k in range(seg)
        ]
        for r, z in profile
    ]


def round_edges(piece: bmesh.types.BMesh, offset: float, steps: int) -> None:
    bmesh.ops.bevel(
        piece,
        geom=list(piece.edges),
        offset=offset,
        segments=steps,
        profile=0.5,
        affect="EDGES",
        clamp_overlap=True,
    )
