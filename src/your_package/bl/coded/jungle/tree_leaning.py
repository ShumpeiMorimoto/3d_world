import math

from your_package.bl.coded.jungle._green import LIT, MID, SHADE, bent_trunk, fin, limb, lump
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tree_leaning", "tree", (11.7, 7.5, 15.8))


def build(k: Kit) -> None:
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.5
        fin(k, 1.8, 2.6 + 0.6 * (i % 2), 0.35, a, "log")
    bent_trunk(k, [
        (0.0, 0.0, 0.0, 1.0), (0.2, 0.0, 3.0, 0.85), (1.2, 0.2, 6.0, 0.72),
        (2.8, 0.4, 8.6, 0.6), (4.8, 0.6, 10.4, 0.46), (6.4, 0.6, 11.2, 0.3),
    ])  # fmt: skip
    limb(k, (2.0, 0.3, 7.2), (0.2, 1.4, 9.4), 0.3, 0.16, "log", seg=6)
    lump(k, 41, (4.6, 4.2, 2.8), (0.2, 1.4, 8.8), SHADE, 12)
    lump(k, 42, (8.0, 7.0, 3.6), (5.6, 0.4, 10.0), SHADE, 16)
    lump(k, 43, (6.0, 5.6, 3.6), (4.6, -0.8, 11.6), MID, 14)
    lump(k, 44, (5.2, 5.0, 3.2), (7.0, 1.0, 11.4), MID, 14)
    lump(k, 45, (4.0, 3.8, 2.8), (5.6, 0.2, 13.0), LIT, 12)
    lump(k, 46, (2.6, 2.6, 1.8), (1.0, 1.4, 10.8), LIT, 8)
