import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points

LIT = ("olive", "palm_hi", "palm")
MID = ("palm_hi", "palm", "palm")
SHADE = ("palm", "palm", "palm")
Pt = tuple[float, float, float]


def lump(k: Kit, seed: int, size: Pt, at: Pt, trio: tuple[str, str, str], n: int = 14) -> None:
    k.hull(rock_points(seed, size, n, rough=0.3), *trio, at=at)


def limb(k: Kit, a: Pt, b: Pt, ra: float, rb: float, color: str, seg: int = 6) -> None:
    pts: list[Pt] = []
    for (px, py, pz), r in ((a, ra), (b, rb)):
        for i in range(seg):
            t = 2 * math.pi * i / seg
            pts.append((px + r * math.cos(t), py + r * math.sin(t), pz))
    k.hull(pts, color, color, color)


def trunk(k: Kit, h: float, r0: float, r1: float) -> None:
    for i in range(3):
        ra = r0 + (r1 - r0) * i / 3
        rb = r0 + (r1 - r0) * (i + 1) / 3
        k.cyl(0, 0, h * i / 3, ra, h / 3, ("bark", "log")[i % 2], seg=8, r2=rb)
    k.cyl(0, 0, 0, 0.75, 0.05, "graphite", seg=10)
