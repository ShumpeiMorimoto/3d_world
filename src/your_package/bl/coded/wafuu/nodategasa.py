from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("nodategasa", "prop", (2.1, 2.1, 2.2), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.3, 0.1, "gray", seg=8)
    k.cyl(0, 0, 0.1, 0.04, 1.9, "brown", seg=6)
    k.cyl(0, 0, 1.8, 1.05, 0.35, "red", seg=12, r2=0.05)
    k.cyl(0, 0, 2.14, 0.06, 0.06, "char", seg=6)
