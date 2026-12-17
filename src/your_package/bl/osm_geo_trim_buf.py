from collections.abc import Sequence
from dataclasses import dataclass, field

from your_package.bl.trim_rows import ROWS

Vec3 = tuple[float, float, float]
V_EPS = 1e-9


@dataclass(slots=True)
class TrimBuf:
    verts: list[Vec3] = field(default_factory=list)
    faces: list[tuple[int, ...]] = field(default_factory=list)
    uvs: list[tuple[float, float]] = field(default_factory=list)
    tints: list[str | None] = field(default_factory=list)

    def quad(
        self,
        pts: Sequence[Vec3],
        row: str,
        tex_us: Sequence[float],
        vs: Sequence[float],
        tint: str | None,
    ) -> None:
        if any(v < -V_EPS or v > 1.0 + V_EPS for v in vs):
            raise ValueError(f"v outside row {row}: {vs}")
        r = ROWS[row]
        base = len(self.verts)
        self.verts.extend(pts)
        self.uvs.extend(r.sheet_uv(u, v) for u, v in zip(tex_us, vs, strict=True))
        self.faces.append(tuple(range(base, base + len(pts))))
        self.tints.append(tint)

    def tris(self) -> int:
        return sum(len(f) - 2 for f in self.faces)

    def extend(self, other: "TrimBuf") -> None:
        base = len(self.verts)
        self.verts.extend(other.verts)
        self.uvs.extend(other.uvs)
        self.faces.extend(tuple(i + base for i in f) for f in other.faces)
        self.tints.extend(other.tints)
