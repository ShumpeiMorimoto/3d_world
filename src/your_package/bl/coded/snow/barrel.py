from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("barrel", "prop", (0.9, 0.9, 1.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.4, 0.45, "dbrown", seg=10, r2=0.46)
    k.cyl(0, 0, 0.45, 0.46, 0.45, "dbrown", seg=10, r2=0.4)
    for z in (0.08, 0.7):
        k.cyl(0, 0, z, 0.43, 0.07, "slate", seg=10)
    k.cyl(0, 0, 0.88, 0.37, 0.05, "snow", seg=10)
    k.box(0.15, 0.1, 0.9, 0.4, 0.3, 0.1, "snow")
