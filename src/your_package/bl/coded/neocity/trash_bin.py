from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("trash_bin", "prop", (0.74, 0.74, 1.02), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.33, 0.9, "steel", seg=10, r2=0.35)
    k.cyl(0, 0, 0.9, 0.37, 0.12, "yellow", seg=10)
    k.box(0, -0.33, 0.55, 0.3, 0.06, 0.12, "graphite")
    k.cyl(0, 0, 0.2, 0.345, 0.08, "pearl", seg=10)
