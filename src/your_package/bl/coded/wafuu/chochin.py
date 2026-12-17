from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("chochin", "prop", (0.42, 0.95, 1.95))


def build(k: Kit) -> None:
    k.cyl(0, 0.15, 0, 0.14, 0.06, "gray", seg=8)
    k.box(0, 0.15, 0.06, 0.1, 0.1, 1.85, "dbrown")
    k.box(0, -0.15, 1.65, 0.1, 0.7, 0.1, "dbrown")
    k.cyl(0, -0.45, 0.95, 0.12, 0.04, "char", seg=12)
    k.cyl(0, -0.45, 0.99, 0.12, 0.14, "red", seg=12, r2=0.2)
    k.cyl(0, -0.45, 1.13, 0.2, 0.16, "red", seg=12)
    k.cyl(0, -0.45, 1.29, 0.2, 0.14, "red", seg=12, r2=0.12)
    k.cyl(0, -0.45, 1.43, 0.12, 0.04, "char", seg=12)
    k.box(0, -0.65, 1.15, 0.07, 0.02, 0.12, "white")
