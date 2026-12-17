import math

from your_package.bl.coded.jungle._green import LIT, MID, SHADE, fin, lump, trunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tree_emergent", "tree", (11.0, 7.0, 26.0))


def build(k: Kit) -> None:
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        fin(k, 2.2 + 0.4 * (i % 2), 5.0 + 0.8 * (i % 3), 0.4, a, "log")
    trunk(k, 20.0, 1.2, 0.5, 7, ("bark", "log"), seg=8)
    lump(k, 31, (7.4, 7.0, 3.4), (0, 0, 17.6), SHADE, 16)
    lump(k, 32, (4.2, 3.8, 2.6), (3.6, 1.2, 17.8), MID, 12)
    lump(k, 33, (3.8, 3.6, 2.4), (-3.4, -1.4, 18.2), LIT, 12)
    lump(k, 34, (6.2, 5.8, 3.4), (0.7, 0.4, 19.4), MID, 14)
    lump(k, 35, (4.8, 4.6, 3.0), (-0.6, -0.4, 21.4), MID, 14)
    lump(k, 36, (3.6, 3.4, 2.6), (0.3, 0.2, 23.0), LIT, 12)
    lump(k, 37, (2.2, 2.2, 1.6), (0, 0, 24.4), LIT, 8)
