import math
import random
from dataclasses import dataclass

from your_package.bl.coded.prim import Kit

Cell = tuple[float, float, float, float]
T = 0.03


@dataclass(frozen=True)
class Frame:
    ox: float = 0.0
    oy: float = 0.0
    rz: float = 0.0

    def pt(self, u: float, d: float) -> tuple[float, float]:
        c, s = math.cos(self.rz), math.sin(self.rz)
        return (self.ox + u * c - d * s, self.oy + u * s + d * c)


def partition(rnd: random.Random, w: float, h: float, n: int) -> list[Cell]:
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
    e = 1e-6
    ox = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    oy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return (abs(ox) < e and oy > e) or (abs(oy) < e and ox > e)


def _other(accents: tuple[str, str], under: str) -> str:
    return accents[1] if accents[0] == under else accents[0]


def paint(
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
    gap: float = 0.03,
) -> None:
    """Colour planes plus a disc and a slash; local frame f, face at local y=plane."""
    rnd = random.Random(seed)
    chosen: list[tuple[Cell, str]] = []
    for cell in partition(rnd, w, h, n):
        near = {col for other, col in chosen if _touch(cell, other)}
        col = rnd.choice([c for c in colors if c not in near] or list(colors))
        chosen.append((cell, col))
        u, v, cw, ch = cell
        x, y = f.pt(u + cw / 2 - w / 2, plane + out * T / 2)
        k.box(x, y, v0 + v + gap / 2, cw - gap, T, ch - gap, col, rz=f.rz)
    d0 = plane + (T if out > 0 else -2 * T)
    ranked = sorted(chosen, key=lambda c: -c[0][2] * c[0][3])
    (u, v, cw, ch), _ = ranked[0]
    r = 0.38 * min(cw, ch)
    x, y = f.pt(u + cw / 2 - w / 2, d0)
    k.cyl(x, y, v0 + v + ch / 2, r, T, _other(accents, ranked[0][1]), seg=10, axis="y", rz=f.rz)
    (u, v, cw, ch), under = ranked[min(2, len(ranked) - 1)]
    a, b = u - w / 2, v0 + v
    pts = [
        (a + 0.1 * cw, b + 0.1 * ch),
        (a + 0.45 * cw, b + 0.1 * ch),
        (a + 0.9 * cw, b + 0.9 * ch),
        (a + 0.55 * cw, b + 0.9 * ch),
    ]
    k.extrude(pts, "xz", d0, d0 + T, _other(accents[::-1], under), rz=f.rz, at=(f.ox, f.oy))


def strut(
    k: Kit,
    plane: str,
    a0: float,
    a1: float,
    p: tuple[float, float],
    q: tuple[float, float],
    t: float,
    color: str,
) -> None:
    dx, dz = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dz)
    nx, nz = -dz / length * t / 2, dx / length * t / 2
    pts = [
        (p[0] + nx, p[1] + nz),
        (q[0] + nx, q[1] + nz),
        (q[0] - nx, q[1] - nz),
        (p[0] - nx, p[1] - nz),
    ]
    k.extrude(pts, plane, a0, a1, color)
