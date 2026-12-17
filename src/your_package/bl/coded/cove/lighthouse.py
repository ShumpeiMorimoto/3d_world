import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("lighthouse", "tower", (8.2, 8.2, 18.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 4.2, 1.5, "stone", seg=12, r2=3.6)
    z = 1.5
    for i, color in enumerate(("white", "red", "white", "red")):
        k.cyl(0, 0, z, 3.4 - 0.3 * i, 3.0, color, seg=12, r2=3.4 - 0.3 * (i + 1))
        z += 3.0
    k.cyl(0, 0, 13.5, 3.1, 0.35, "dbrown", seg=12)
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        k.box(2.9 * math.cos(a), 2.9 * math.sin(a), 13.85, 0.14, 0.14, 0.9, "char")
    k.cyl(0, 0, 13.85, 1.6, 2.2, "yellow", seg=8)
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.box(1.62 * math.cos(a), 1.62 * math.sin(a), 13.85, 0.16, 0.16, 2.2, "char", rz=a)
    k.cyl(0, 0, 16.05, 2.0, 0.3, "char", seg=8)
    k.cyl(0, 0, 16.35, 1.9, 1.0, "red", seg=8, r2=0.2)
    k.cyl(0, 0, 17.35, 0.12, 0.65, "char", seg=6)
    k.box(0, -4.25, 0, 1.6, 0.4, 2.6, "dbrown")
    k.box(0, -4.3, 2.6, 2.0, 0.5, 0.2, "rock_dk")
    for z0 in (5.0, 9.0):
        k.box(0, -3.0, z0, 0.5, 0.4, 1.0, "char")
