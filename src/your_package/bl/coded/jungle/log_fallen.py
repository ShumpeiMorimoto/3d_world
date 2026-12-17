from your_package.bl.coded.jungle._green import fin, lump
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("log_fallen", "plant", (6.17, 1.02, 1.3))


def build(k: Kit) -> None:
    k.cyl(-1.2, 0, 0.5, 0.5, 2.0, "log", seg=8, axis="x", r2=0.5)
    k.cyl(0.8, 0.05, 0.45, 0.46, 2.0, "driftwood", seg=8, axis="x", r2=0.38)
    k.cyl(2.7, 0.2, 0.37, 0.38, 0.5, "log", seg=8, axis="x", r2=0.2)
    fin(k, 0.8, 0.8, 0.2, 3.6, "log", at=(-2.2, 0.0))
    fin(k, 0.7, 0.7, 0.2, 2.4, "log", at=(-2.2, 0.0))
    lump(k, 81, (2.2, 0.8, 0.35), (-0.7, 0.0, 0.95), ("moss", "vine", "vine"), 10)
    lump(k, 82, (0.5, 0.4, 0.3), (0.5, -0.2, 0.9), ("orange", "orange", "orange"), 7)
    lump(k, 83, (0.4, 0.4, 0.25), (1.6, 0.2, 0.8), ("orange", "orange", "orange"), 7)
