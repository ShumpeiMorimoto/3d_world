from collections.abc import Sequence
from dataclasses import dataclass, field
from math import cos, hypot, pi, sin

from your_package.bl.osm_geo_trim_buf import TrimBuf

Vec3 = tuple[float, float, float]
CHUNK_M = 128.0


@dataclass(slots=True)
class MeshBuf:
    verts: list[Vec3] = field(default_factory=list)
    faces: list[tuple[int, ...]] = field(default_factory=list)
    colors: list[str] = field(default_factory=list)
    trim: TrimBuf = field(default_factory=TrimBuf)

    def poly(self, pts: Sequence[Vec3], color: str) -> None:
        base = len(self.verts)
        self.verts.extend(pts)
        self.faces.append(tuple(range(base, base + len(pts))))
        self.colors.append(color)

    def tris(self) -> int:
        return sum(len(f) - 2 for f in self.faces) + self.trim.tris()

    def extend(self, other: "MeshBuf") -> None:
        base = len(self.verts)
        self.verts.extend(other.verts)
        self.faces.extend(tuple(i + base for i in f) for f in other.faces)
        self.colors.extend(other.colors)
        self.trim.extend(other.trim)


class ChunkedBuf:
    """Meshes keyed by a CHUNK_M grid cell so the viewer can cull them."""

    def __init__(self) -> None:
        self.chunks: dict[tuple[int, int], MeshBuf] = {}

    def at(self, x: float, y: float) -> MeshBuf:
        key = (int(x // CHUNK_M), int(y // CHUNK_M))
        return self.chunks.setdefault(key, MeshBuf())

    def tris(self) -> int:
        return sum(b.tris() for b in self.chunks.values())


def quad(buf: MeshBuf, a: Vec3, b: Vec3, c: Vec3, d: Vec3, color: str) -> None:
    buf.poly((a, b, c, d), color)


def flat_quad(
    buf: MeshBuf,
    cx: float,
    cy: float,
    ux: float,
    uy: float,
    half_l: float,
    half_w: float,
    z: float,
    color: str,
) -> None:
    """Upward-facing rectangle centred on (cx, cy); (ux, uy) is the unit long axis."""
    vx, vy = -uy, ux
    pts = [
        (cx - ux * half_l - vx * half_w, cy - uy * half_l - vy * half_w, z),
        (cx + ux * half_l - vx * half_w, cy + uy * half_l - vy * half_w, z),
        (cx + ux * half_l + vx * half_w, cy + uy * half_l + vy * half_w, z),
        (cx - ux * half_l + vx * half_w, cy - uy * half_l + vy * half_w, z),
    ]
    buf.poly(pts, color)


def disc(buf: MeshBuf, cx: float, cy: float, r: float, z: float, color: str, n: int) -> None:
    pts = [(cx + r * cos(2 * pi * k / n), cy + r * sin(2 * pi * k / n), z) for k in range(n)]
    buf.poly(pts, color)


def box(
    buf: MeshBuf, cx: float, cy: float, w: float, d: float, z0: float, h: float, top: str, side: str
) -> None:
    x0, x1, y0, y1, z1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0 + h
    quad(buf, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), top)
    quad(buf, (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), side)
    quad(buf, (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), side)
    quad(buf, (x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), side)
    quad(buf, (x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), side)


def unit(ax: float, ay: float, bx: float, by: float) -> tuple[float, float, float]:
    length = hypot(bx - ax, by - ay)
    return (bx - ax) / length, (by - ay) / length, length
