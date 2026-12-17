from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_tree", "plant", (3.2, 2.6, 6.5))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.6, 0.06, "graphite", seg=10)
    k.cyl(0, 0, 0.06, 0.14, 3.8, "dbrown", seg=8, r2=0.1)
    k.blob(0, 0, 4.8, 1.5, 1.5, 1.4, "leaf")
    k.blob(0.7, 0.3, 5.6, 1.0, 1.0, 0.9, "green")
    k.blob(-0.7, -0.3, 4.1, 1.0, 1.0, 0.8, "leaf")
