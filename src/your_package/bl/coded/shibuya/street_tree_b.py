import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._tree import LIT, MID, SHADE, lump, trunk
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_tree_b", "tree", (3.6, 3.6, 5.0))


def build(k: Kit) -> None:
    trunk(k, 2.2, 0.17, 0.11)
    for i in range(4):
        a = math.radians(30 + 90 * i)
        lump(k, 40 + i, (1.8, 1.8, 1.3), (1.0 * math.cos(a), 1.0 * math.sin(a), 2.4), SHADE, 10)
    for i in range(3):
        a = math.radians(70 + 120 * i)
        lump(k, 50 + i, (1.8, 1.8, 1.3), (0.5 * math.cos(a), 0.5 * math.sin(a), 3.2), MID, 10)
    lump(k, 60, (2.0, 1.9, 1.3), (0.0, 0.1, 3.7), LIT, 12)
