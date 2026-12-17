from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("fish_rack", "prop", (3.0, 1.0, 2.0))


def build(k: Kit) -> None:
    for x in (-1.4, 1.4):
        for y in (-0.4, 0.4):
            k.cyl(x, y, 0, 0.07, 1.9, "dbrown", seg=6)
        k.box(x, 0, 1.7, 0.1, 0.9, 0.1, "driftwood")
    for y in (-0.4, 0.4):
        k.box(0, y, 1.85, 3.0, 0.07, 0.07, "driftwood")
    k.box(0, 0, 1.0, 2.9, 0.06, 0.06, "rope")
    for i in range(8):
        c = "silver" if i % 2 else "teal"
        k.box(-1.2 + 0.34 * i, -0.4, 1.2, 0.1, 0.1, 0.55, c)
        k.box(-1.2 + 0.34 * i, 0.4, 1.3, 0.1, 0.1, 0.5, "teal" if i % 2 else "silver")
