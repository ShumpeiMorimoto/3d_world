import math
import random
from dataclasses import dataclass

from your_package.bl.coded.prim import Kit

Cell = tuple[float, float, float, float]
T = 0.04


@dataclass(frozen=True)
class Frame:
    ox: float = 0.0
    oy: float = 0.0
    rz: float = 0.0

    def pt(self, u: float, d: float) -> tuple[float, float]:
        c, s = math.cos(self.rz), math.sin(self.rz)
        return (self.ox + u * c - d * s, self.oy + u * s + d * c)


def _split(rnd: random.Random, w: float, h: float, n: int) -> list[Cell]:
    cells: list[Cell] = [(0.0, 0.0, w, h)]
    while len(cells) < n:
        cells.sort(key=lambda c: -c[2] * c[3])
        u, v, cw, ch = cells.pop(0)
        r = rnd.uniform(0.34, 0.66)
        if cw >= ch:
            cells += [(u, v, cw * r, ch), (u + cw * r, v, cw * (1 - r), ch)]
        else:
            cells += [(u, v, cw, ch * r), (u, v + ch * r, cw, ch * (1 - r))]
    return cells


def _touch(a: Cell, b: Cell) -> bool:
    ox = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    oy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return (abs(ox) < 1e-6 and oy > 1e-6) or (abs(oy) < 1e-6 and ox > 1e-6)


def panel(
    k: Kit,
    f: Frame,
    plane: float,
    out: int,
    w: float,
    v0: float,
    h: float,
    seed: int,
    colors: tuple[str, ...],
    accents: tuple[str, str],
    n: int = 8,
    gap: float = 0.04,
) -> None:
    """Colour planes plus a disc and a slash on the face at local y=plane; no text, no logo."""
    rnd = random.Random(seed)
    chosen: list[tuple[Cell, str]] = []
    for cell in _split(rnd, w, h, n):
        near = {c for o, c in chosen if _touch(cell, o)}
        col = rnd.choice([c for c in colors if c not in near] or list(colors))
        chosen.append((cell, col))
        u, v, cw, ch = cell
        x, y = f.pt(u + cw / 2 - w / 2, plane + out * T / 2)
        k.box(x, y, v0 + v + gap / 2, cw - gap, T, ch - gap, col, rz=f.rz)
    d0 = plane + (T if out > 0 else -2 * T)
    ranked = sorted(chosen, key=lambda c: -c[0][2] * c[0][3])

    def other(under: str) -> str:
        return accents[1] if accents[0] == under else accents[0]

    (u, v, cw, ch), under = ranked[0]
    x, y = f.pt(u + cw / 2 - w / 2, d0)
    k.cyl(x, y, v0 + v + ch / 2, 0.36 * min(cw, ch), T, other(under), seg=12, axis="y", rz=f.rz)
    (u, v, cw, ch), under = ranked[min(2, len(ranked) - 1)]
    a, b = u - w / 2, v0 + v
    pts = [(a + 0.1 * cw, b + 0.1 * ch), (a + 0.45 * cw, b + 0.1 * ch)]
    pts += [(a + 0.9 * cw, b + 0.9 * ch), (a + 0.55 * cw, b + 0.9 * ch)]
    k.extrude(pts, "xz", d0, d0 + T, other(under), rz=f.rz, at=(f.ox, f.oy))
