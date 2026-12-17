import math

from your_package.bl.coded.jungle._green import LIT, MID, SHADE, fin, hanging, limb, lump, trunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tree_spreading", "tree", (11.8, 11.0, 10.2))


def build(k: Kit) -> None:
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.2
        fin(k, 1.8, 2.2 + 0.5 * (i % 2), 0.4, a, "log")
    trunk(k, 4.2, 1.1, 0.8, 3, ("bark", "log"), seg=8)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.7
        limb(k, (0, 0, 3.6), (3.6 * math.cos(a), 3.6 * math.sin(a), 5.2), 0.45, 0.28, "log", seg=6)
    lump(k, 51, (7.6, 7.4, 3.8), (0, 0, 4.6), SHADE, 16)
    for i, (x, y) in enumerate(((3.6, 2.6), (-3.2, 3.2), (-3.6, -2.6), (2.8, -3.4))):
        lump(k, 52 + i, (4.6, 4.4, 3.4), (x, y, 4.2 + 0.2 * i), MID if i % 2 else SHADE, 14)
    lump(k, 57, (5.0, 4.6, 3.0), (-0.4, 0.4, 6.4), MID, 14)
    lump(k, 58, (3.4, 3.2, 2.2), (-1.2, 1.2, 8.0), LIT, 10)
    lump(k, 59, (3.2, 3.0, 2.2), (2.4, -1.0, 7.4), LIT, 10)
    for i, (x, y, ln) in enumerate(
        ((3.0, 3.4, 3.2), (-3.0, 3.6, 3.8), (-4.0, -1.0, 3.0), (1.0, -4.0, 3.4), (4.6, -0.6, 2.6))
    ):
        hanging(k, x, y, 4.4, ln, 70 + 3 * i)
