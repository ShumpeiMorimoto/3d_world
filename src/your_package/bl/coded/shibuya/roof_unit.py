from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("roof_unit", "prop", (4.2, 1.1, 1.3), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 4.2, 1.1, 0.15, "graphite")
    for i in range(4):
        x = -1.5 + 1.0 * i
        k.box(x, 0, 0.15, 0.9, 0.7, 1.05, "pearl", bevel=0.03)
        k.cyl(x, -0.37, 0.65, 0.3, 0.03, "graphite", seg=8, axis="y")
        k.cyl(x, -0.4, 0.65, 0.09, 0.03, "steel", seg=6, axis="y")
        k.box(x, 0, 1.2, 0.8, 0.6, 0.1, "silver")
