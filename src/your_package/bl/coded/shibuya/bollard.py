from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bollard", "prop", (0.22, 0.22, 0.8), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.11, 0.06, "graphite", seg=8)
    k.cyl(0, 0, 0.06, 0.1, 0.68, "silver", seg=8)
    k.cyl(0, 0, 0.5, 0.105, 0.12, "red", seg=8)
    k.cyl(0, 0, 0.74, 0.1, 0.06, "steel", seg=8, r2=0.06)
