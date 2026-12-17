from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import strut
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_lamp", "prop", (2.5, 0.56, 8.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.28, 0.5, "graphite", seg=8, r2=0.2)
    k.cyl(0, 0, 0.5, 0.16, 7.2, "silver", seg=8, r2=0.09)
    strut(k, "xz", -0.05, 0.05, (0.0, 7.4), (1.6, 7.75), 0.12, "silver")
    k.box(1.7, 0, 7.55, 1.1, 0.4, 0.14, "steel", bevel=0.03)
    k.box(1.7, 0, 7.5, 0.9, 0.3, 0.05, "pearl")
    k.cyl(0, 0, 7.7, 0.1, 0.3, "steel", seg=6)
