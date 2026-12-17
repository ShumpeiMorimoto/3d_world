from your_package.bl.coded.jungle._green import LIT, lump
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("shrub_a", "plant", (2.45, 1.65, 1.5))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.12, 0.4, "jungle_dk", seg=6)
    lump(k, 31, (1.6, 1.5, 0.9), (-0.4, 0.1, 0.3), ("palm", "palm", "jungle_dk"), 12)
    lump(k, 32, (1.5, 1.4, 0.9), (0.5, -0.1, 0.3), ("palm_hi", "palm", "palm"), 12)
    lump(k, 33, (1.3, 1.2, 0.7), (0.0, 0.1, 0.8), LIT, 10)
    for x, y, z in ((-0.9, -0.5, 0.8), (0.9, 0.3, 0.9), (0.1, -0.7, 0.7)):
        lump(k, int(abs(x * 9)) + 1, (0.2, 0.2, 0.2), (x, y, z), ("red", "red", "red"), 6)
