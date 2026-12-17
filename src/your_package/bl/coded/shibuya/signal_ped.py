from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("signal_ped", "prop", (0.5, 0.3, 3.0), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.12, 0.25, "graphite", seg=8, r2=0.08)
    k.cyl(0, 0, 0.25, 0.07, 2.6, "silver", seg=8, r2=0.055)
    k.box(0, 0, 2.2, 0.5, 0.22, 0.8, "graphite", bevel=0.03)
    k.cyl(0, -0.14, 2.77, 0.17, 0.04, "red", seg=8, axis="y")
    k.cyl(0, -0.14, 2.43, 0.17, 0.04, "cyan", seg=8, axis="y")
    k.box(0, -0.2, 2.68, 0.08, 0.02, 0.18, "pearl")
    k.box(0, -0.2, 2.34, 0.08, 0.02, 0.18, "pearl")
    k.box(0, -0.12, 1.1, 0.14, 0.12, 0.26, "yellow")
