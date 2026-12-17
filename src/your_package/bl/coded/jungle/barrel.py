from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("barrel", "prop", (0.9, 0.9, 1.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.38, 0.35, "plank", seg=10, r2=0.45)
    k.cyl(0, 0, 0.35, 0.45, 0.3, "plank", seg=10, r2=0.45)
    k.cyl(0, 0, 0.65, 0.45, 0.35, "plank", seg=10, r2=0.38)
    for z, r in ((0.1, 0.4), (0.38, 0.465), (0.6, 0.465), (0.88, 0.4)):
        k.cyl(0, 0, z, r, 0.07, "log", seg=10)
    k.cyl(0, 0, 0.98, 0.34, 0.02, "driftwood", seg=10)
