import math

from your_package.bl.coded.jungle._green import LIT, MID, SHADE, fin, lump, trunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tree_buttress_a", "tree", (10.5, 9.1, 19.4))


def build(k: Kit) -> None:
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.2
        fin(k, 2.4 + 0.4 * (i % 2), 4.2 + 0.8 * (i % 3), 0.4, a, "log")
    trunk(k, 14.0, 1.1, 0.7, 4, ("bark", "log"), seg=8)
    for a, z in ((0.5, 10.5), (2.6, 11.5), (4.5, 12.0)):
        k.extrude(
            [(0, z), (2.6, z + 1.6), (2.6, z + 2.0), (0, z + 0.7)],
            "xz",
            -0.2,
            0.2,
            "bark",
            rz=a,
        )
    lump(k, 1, (10.0, 9.0, 3.8), (0, 0, 13.4), SHADE, 16)
    lump(k, 2, (7.4, 7.0, 3.4), (1.6, 1.0, 15.6), MID, 16)
    lump(k, 3, (6.0, 6.4, 2.8), (-2.2, -1.4, 16.2), LIT, 14)
    lump(k, 4, (4.6, 4.4, 2.6), (2.4, -2.4, 15.0), LIT, 12)
    lump(k, 5, (4.4, 4.2, 2.4), (-0.4, 0.6, 17.0), LIT, 12)
    lump(k, 6, (0.9, 0.9, 0.6), (3.8, 1.5, 13.3), ("red", "red", "red"), 8)
    lump(k, 7, (0.8, 0.8, 0.6), (-3.6, -2.0, 13.0), ("red", "red", "red"), 8)
