from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("fountain", "structure", (8.0, 8.0, 4.1), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 4.0, 0.7, "silver", seg=16)
    k.cyl(0, 0, 0.55, 3.6, 0.22, "glass", seg=16)
    k.cyl(0, 0, 0.7, 0.7, 1.3, "pearl", seg=12, r2=0.5)
    k.cyl(0, 0, 2.0, 0.7, 0.5, "silver", seg=12, r2=1.6)
    k.cyl(0, 0, 2.45, 1.45, 0.08, "glass", seg=12)
    k.cyl(0, 0, 2.5, 0.12, 1.6, "cyan", seg=8, r2=0.06)
    for x, y in ((2.4, 0), (-2.4, 0), (0, 2.4), (0, -2.4)):
        k.cyl(x, y, 0.7, 0.1, 1.2, "cyan", seg=8, r2=0.05)
        k.cyl(x, y, 0.2, 0.35, 0.6, "pearl", seg=8)
