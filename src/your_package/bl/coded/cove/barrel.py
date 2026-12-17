from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("barrel", "prop", (1.0, 1.04, 0.9))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.4, 0.45, "plank", seg=10, r2=0.5)
    k.cyl(0, 0, 0.45, 0.5, 0.45, "plank", seg=10, r2=0.4)
    for z in (0.08, 0.38, 0.5, 0.78):
        k.cyl(0, 0, z, 0.52 if 0.3 < z < 0.6 else 0.43, 0.06, "char", seg=10)
    k.cyl(0, 0, 0.88, 0.38, 0.02, "driftwood", seg=10)
