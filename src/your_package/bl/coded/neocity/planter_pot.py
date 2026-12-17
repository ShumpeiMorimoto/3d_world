from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("planter_pot", "prop", (1.2, 1.2, 1.5))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.55, 0.7, "pearl", seg=10, r2=0.6)
    k.cyl(0, 0, 0.45, 0.6, 0.08, "orange", seg=10)
    k.cyl(0, 0, 0.7, 0.5, 0.06, "graphite", seg=10)
    k.blob(0, 0, 1.05, 0.55, 0.55, 0.45, "leaf")
    k.blob(0.2, 0.1, 1.2, 0.3, 0.3, 0.25, "yellow")
