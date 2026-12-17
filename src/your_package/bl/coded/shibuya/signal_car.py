from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("signal_car", "prop", (5.3, 0.5, 6.5))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.26, 0.4, "graphite", seg=8, r2=0.18)
    k.cyl(0, 0, 0.4, 0.15, 5.9, "silver", seg=8, r2=0.1)
    k.box(2.5, 0, 6.0, 5.0, 0.16, 0.18, "silver")
    k.box(0, 0, 6.15, 0.34, 0.34, 0.35, "silver")
    for x in (1.7, 3.3):
        k.box(x, 0, 5.85, 0.1, 0.1, 0.15, "steel")
    k.box(2.5, 0, 5.2, 2.0, 0.36, 0.7, "graphite", bevel=0.04)
    for x, c in ((-0.65, "cyan"), (0.0, "yellow"), (0.65, "red")):
        k.cyl(2.5 + x, -0.2, 5.55, 0.25, 0.05, c, seg=8, axis="y")
        k.box(2.5 + x, -0.27, 5.84, 0.55, 0.14, 0.04, "graphite")
    k.box(0.3, -0.12, 3.5, 0.05, 0.1, 0.6, "steel")
