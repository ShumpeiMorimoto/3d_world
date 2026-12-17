from your_package.bl.coded.jungle._green import lump
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("shrub_b", "plant", (2.35, 1.75, 1.2))


def build(k: Kit) -> None:
    lump(k, 41, (1.5, 1.4, 0.8), (-0.4, 0.0, 0.0), ("palm", "palm", "jungle_dk"), 12)
    lump(k, 42, (1.4, 1.3, 0.8), (0.5, 0.2, 0.0), ("palm_hi", "palm", "palm"), 12)
    lump(k, 43, (1.1, 1.0, 0.6), (0.0, -0.4, 0.5), ("olive", "palm_hi", "palm"), 10)
    for x, y, z in ((-0.8, 0.3, 0.75), (0.7, -0.1, 0.95), (0.1, 0.5, 0.8), (-0.1, -0.5, 1.0)):
        lump(
            k, int(abs(x * 9)) + 3, (0.26, 0.26, 0.2), (x, y, z), ("yellow", "yellow", "yellow"), 6
        )
