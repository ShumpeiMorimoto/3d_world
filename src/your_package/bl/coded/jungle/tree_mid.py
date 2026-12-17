from your_package.bl.coded.jungle._green import LIT, MID, SHADE, lump, trunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tree_mid", "tree", (5.0, 5.0, 8.0))


def build(k: Kit) -> None:
    trunk(k, 5.0, 0.38, 0.25, 3, ("bark", "log"), seg=6)
    for a in range(3):
        k.cyl(0.3 * (a - 1), 0.0, 0, 0.14, 0.5, "log", seg=6, r2=0.08)
    lump(k, 21, (5.0, 4.6, 2.4), (0, 0, 4.6), SHADE, 14)
    lump(k, 22, (3.6, 3.4, 2.2), (0.4, 0.3, 6.0), MID, 12)
    lump(k, 23, (2.6, 2.4, 1.6), (-0.5, -0.3, 7.2), LIT, 10)
