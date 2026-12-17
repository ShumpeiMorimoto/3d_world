from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("net_rack", "prop", (3.7, 0.5, 2.44))


def build(k: Kit) -> None:
    for x in (-1.6, 1.6):
        k.cyl(x, 0, 0, 0.1, 2.4, "dbrown", seg=6)
        k.box(x, 0, 0, 0.5, 0.5, 0.2, "stone")
    k.box(0, 0, 2.3, 3.4, 0.14, 0.14, "driftwood")
    k.box(0, 0, 1.0, 3.0, 0.04, 1.3, "rope")
    for i in range(7):
        k.box(-1.35 + 0.45 * i, 0.0, 1.0, 0.05, 0.08, 1.3, "dbrown")
    for z in (1.25, 1.65, 2.0):
        k.box(0, 0, z, 3.0, 0.08, 0.05, "dbrown")
    for x in (-1.2, 0.0, 1.2):
        k.box(x, -0.1, 0.85, 0.16, 0.16, 0.16, "red")
