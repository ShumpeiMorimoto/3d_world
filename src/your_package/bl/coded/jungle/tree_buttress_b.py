import math

from your_package.bl.coded.jungle._green import LIT, MID, SHADE, fin, hanging, lump, trunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tree_buttress_b", "tree", (12.3, 10.0, 17.2))


def build(k: Kit) -> None:
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.6
        fin(k, 2.8, 5.0 + 0.8 * (i % 2), 0.45, a, "log")
    top = trunk(k, 11.5, 1.0, 0.6, 5, ("bark", "log"), lean=0.1, seg=8)
    lump(k, 11, (9.0, 8.4, 3.8), (top * 0.4 + 0.3, 0, 10.6), SHADE, 16)
    lump(k, 12, (7.0, 7.4, 4.2), (-2.4, 1.6, 12.0), MID, 16)
    lump(k, 13, (7.6, 6.6, 4.2), (2.6, -1.4, 11.8), MID, 16)
    lump(k, 14, (5.6, 5.6, 3.8), (-0.6, -0.4, 13.4), LIT, 14)
    lump(k, 15, (4.4, 4.4, 2.8), (3.4, 2.0, 13.6), LIT, 12)
    lump(k, 16, (4.2, 4.2, 2.6), (-3.8, -2.2, 13.4), MID, 12)
    for i, (x, y, ln) in enumerate(((-3.6, 1.2, 5.0), (3.8, -0.6, 4.2), (0.5, -3.2, 4.6))):
        hanging(k, x, y, 10.6, ln, 30 + 3 * i)
    lump(k, 17, (1.2, 1.2, 0.8), (3.0, -3.0, 14.8), ("purple", "purple", "purple"), 8)
    lump(k, 18, (1.0, 1.0, 0.7), (-2.4, 2.6, 15.4), ("purple", "purple", "purple"), 8)
