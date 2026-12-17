import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._tree import LIT, MID, SHADE, limb, lump, trunk
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_tree_a", "tree", (6.6, 6.6, 9.0))


def build(k: Kit) -> None:
    trunk(k, 3.2, 0.3, 0.2)
    for i in range(4):
        a = math.radians(40 + 90 * i)
        top = (1.3 * math.cos(a), 1.3 * math.sin(a), 5.6)
        limb(k, (0.0, 0.0, 3.0), top, 0.18, 0.1, "bark" if i % 2 else "log")
    for i in range(5):
        a = math.radians(15 + 72 * i)
        lump(k, 10 + i, (3.0, 3.0, 2.0), (2.0 * math.cos(a), 2.0 * math.sin(a), 4.5), SHADE, 12)
    for i in range(4):
        a = math.radians(50 + 90 * i)
        lump(k, 20 + i, (2.8, 2.8, 2.0), (1.2 * math.cos(a), 1.2 * math.sin(a), 6.0), MID, 12)
    lump(k, 30, (3.2, 3.0, 2.0), (0.2, 0.0, 6.9), LIT, 14)
    lump(k, 31, (2.2, 2.0, 1.4), (-0.7, 0.5, 7.6), LIT, 10)
