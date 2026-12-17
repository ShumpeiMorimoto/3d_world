from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_lamp", "prop", (1.5, 0.45, 5.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.22, 0.3, "graphite", seg=8)
    k.cyl(0, 0, 0.3, 0.09, 4.5, "silver", seg=8)
    k.box(0.5, 0, 4.7, 1.1, 0.1, 0.1, "steel")
    k.box(1.0, 0, 4.6, 0.6, 0.35, 0.14, "pearl", bevel=0.03)
    k.box(1.0, 0, 4.56, 0.5, 0.28, 0.05, "cyan")
    k.box(0.0, 0, 4.8, 0.5, 0.35, 0.08, "graphite")
