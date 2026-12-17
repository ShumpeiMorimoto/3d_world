import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points

LIT = ("olive", "palm_hi", "palm")
MID = ("palm_hi", "palm", "jungle_dk")
SHADE = ("palm", "palm", "jungle_dk")


def lump(
    k: Kit, seed: int, size: tuple[float, float, float], at: tuple[float, float, float],
    trio: tuple[str, str, str], n: int = 14, lean: tuple[float, float] = (0.0, 0.0),
) -> None:  # fmt: skip
    k.hull(rock_points(seed, size, n, lean, rough=0.3), *trio, at=at)


def fin(
    k: Kit, length: float, height: float, thick: float, rz: float, color: str,
    at: tuple[float, float] = (0.0, 0.0), z0: float = 0.0,
) -> None:  # fmt: skip
    pts = [(0.0, z0), (length, z0), (length * 0.45, z0 + height * 0.35), (0.0, z0 + height)]
    k.extrude(pts, "xz", -thick / 2, thick / 2, color, rz=rz, at=at)


def frond(
    k: Kit, x: float, y: float, z: float, ang: float, length: float, color: str,
    width: float = 0.4, droop: float = 0.3, thick: float = 0.07,
    rise: float | None = None, reach: float = 1.0,
) -> None:  # fmt: skip
    rise = 0.5 * length if rise is None else rise
    ts = (0.0, 0.33, 0.66, 1.0)
    top = [(length * reach * t, z + rise * t - (rise + droop) * t * t) for t in ts]
    poly = top + [(px, pz - thick) for px, pz in reversed(top)]
    k.extrude(poly, "xz", -width / 2, width / 2, color, rz=ang, at=(x, y))


def trunk(
    k: Kit, h: float, r0: float, r1: float, segs: int, colors: tuple[str, str],
    lean: float = 0.0, seg: int = 8,
) -> float:  # fmt: skip
    dh = h / segs
    for i in range(segs):
        ra = r0 + (r1 - r0) * i / segs
        rb = r0 + (r1 - r0) * (i + 1) / segs
        k.cyl(lean * i * i / segs, 0, i * dh, ra, dh, colors[i % 2], seg=seg, r2=rb)
    return lean * segs


BARK = ("bark", "log")
Pt = tuple[float, float, float]


def limb(k: Kit, a: Pt, b: Pt, ra: float, rb: float, color: str, seg: int = 8) -> None:
    pts: list[Pt] = []
    for (px, py, pz), r in ((a, ra), (b, rb)):
        for i in range(seg):
            t = 2 * math.pi * i / seg
            pts.append((px + r * math.cos(t), py + r * math.sin(t), pz))
    k.hull(pts, color, color, color)


def bent_trunk(k: Kit, spine: list[tuple[float, float, float, float]]) -> None:
    for i, (a, b) in enumerate(zip(spine, spine[1:], strict=False)):
        limb(k, a[:3], b[:3], a[3], b[3], BARK[i % 2])


def hanging(k: Kit, x: float, y: float, z_top: float, length: float, seed: int) -> None:
    k.box(x, y, z_top - length, 0.2, 0.12, length, "jungle_dk")
    for i, f in enumerate((0.7, 0.4, 0.12)):
        s = 1 if (seed + i) % 2 else -1
        lump(k, seed + i, (0.9, 0.5, 0.7), (x + s * 0.4, y, z_top - length * (1 - f)), MID, 8)


def strip(
    k: Kit, a: tuple[float, float], b: tuple[float, float], w: float, y: float, d: float,
    color: str = "vine", w1: float | None = None,
) -> None:  # fmt: skip
    v = w if w1 is None else w1
    pts = [(a[0] - w / 2, a[1]), (a[0] + w / 2, a[1]), (b[0] + v / 2, b[1]), (b[0] - v / 2, b[1])]
    k.extrude(pts, "xz", y - d / 2, y + d / 2, color)
