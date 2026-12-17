import math
from collections.abc import Sequence

from your_package.bl.coded.prim import Kit

Pt = tuple[float, float]


def strut(
    k: Kit, plane: str, a0: float, a1: float, p: Pt, q: Pt, t: float, color: str, bevel: float = 0.0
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
    k.extrude(pts, plane, a0, a1, color, bevel=bevel)


def column(
    k: Kit, x: float, y: float, z0: float, h: float, r: float, color: str, cap: str, seg: int = 8
) -> None:
    profile = [
        (0.0, 0.0),
        (r * 1.9, 0.0),
        (r * 1.9, 0.05),
        (r * 1.35, 0.12),
        (r, 0.2),
        (r * 0.85, h - 0.25),
        (r * 1.25, h - 0.12),
        (r * 1.25, h),
        (0.0, h),
    ]
    k.lathe(profile, color, seg=seg, at=(x, y, z0))
    k.lathe(
        [(0.0, h - 0.12), (r * 1.3, h - 0.12), (r * 1.3, h - 0.06), (0.0, h - 0.06)],
        cap,
        seg=seg,
        at=(x, y, z0),
    )


def zigzag(
    k: Kit, x0: float, x1: float, y: float, zlo: float, zhi: float, n: int, r: float, color: str
) -> None:
    pts = [(x0 + (x1 - x0) * i / n, y, zlo if i % 2 == 0 else zhi) for i in range(n + 1)]
    k.tube(pts, r, color, seg=6)


def insulator(
    k: Kit, x: float, y: float, z0: float, color: str, discs: int = 3, r: float = 0.1
) -> None:
    prof: list[Pt] = [(0.0, 0.0), (r * 0.5, 0.0)]
    z = 0.0
    for _ in range(discs):
        prof += [(r * 0.45, z + 0.04), (r, z + 0.05), (r, z + 0.07), (r * 0.5, z + 0.1)]
        z += 0.1
    prof.append((0.0, z))
    k.lathe(prof, color, seg=8, at=(x, y, z0))


def bulb(k: Kit, x: float, y: float, z: float, color: str, r: float = 0.07) -> None:
    k.lathe([(0.0, 0.0), (r, r), (0.0, 2 * r)], color, seg=6, at=(x, y, z))


def rail(k: Kit, pts: Sequence[tuple[float, float, float]], r: float, color: str) -> None:
    k.tube(list(pts), r, color, seg=6)
