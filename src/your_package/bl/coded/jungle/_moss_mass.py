import math
import random

from your_package.bl.coded.jungle._stone import FACE, MOSS
from your_package.bl.coded.prim import Kit

Pt = tuple[float, float, float]


def _ring(rnd: random.Random, n: int, rx: float, ry: float, z: float, off: float = 0.0) -> list[Pt]:
    out: list[Pt] = []
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-0.2, 0.2)) / n
        j = rnd.uniform(0.88, 1.12)
        out.append((off + rx * j * math.cos(a), ry * j * math.sin(a), z))
    return out


def drape_mass(
    k: Kit, f: str, half: float, u: float, z_top: float, w: float, drop: float, seed: int
) -> None:
    rnd = random.Random(seed)
    sx, sy = FACE[f]
    r = half + 0.1
    x, y = (sx * r, u) if sx else (u, sy * r)
    pts = _ring(rnd, 5, w * 0.4, 0.4, drop)
    pts += _ring(rnd, 6, w * 0.5, 0.45, drop * 0.5)
    pts += _ring(rnd, 4, w * 0.22, 0.3, 0.0, rnd.uniform(-0.2, 0.2) * w)
    k.hull(pts, *MOSS, at=(x, y, z_top - drop), rz=0.0 if sy else math.pi / 2)


def mound(k: Kit, at: Pt, w: float, d: float, h: float, seed: int) -> None:
    rnd = random.Random(seed)
    pts = _ring(rnd, 8, w / 2, d / 2, 0.0)
    pts += _ring(rnd, 6, w * 0.36, d * 0.36, h * 0.65)
    pts.append((rnd.uniform(-0.1, 0.1) * w, 0.0, h))
    k.hull(pts, *MOSS, at=at)
