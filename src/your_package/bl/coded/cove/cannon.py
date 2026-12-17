from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cannon", "prop", (1.3, 2.3, 1.0))


def build(k: Kit) -> None:
    for s in (-1, 1):
        k.box(s * 0.4, 0.2, 0.3, 0.16, 1.6, 0.4, "dbrown")
        k.cyl(s * 0.5 - 0.06, 0.55, 0.32, 0.32, 0.12, "driftwood", seg=10, axis="x")
    k.cyl(0, -1.2, 0.72, 0.2, 1.9, "char", seg=10, axis="y", r2=0.3)
    k.cyl(0, -1.2, 0.72, 0.25, 0.12, "rock_dk", seg=10, axis="y")
    k.box(0, 0.6, 0.72, 0.3, 0.3, 0.3, "rock_dk")
    k.box(0, 0.5, 0.2, 0.8, 0.14, 0.3, "dbrown")
