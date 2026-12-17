from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("matsu", "plant", (3.8, 2.6, 4.4))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.3, 2.0, "dbrown", seg=8, r2=0.22)
    k.cyl(0.25, 0, 2.0, 0.22, 1.2, "dbrown", seg=8, r2=0.14)
    k.cyl(0.1, 0, 3.1, 0.14, 0.9, "dbrown", seg=8, r2=0.1)
    k.blob(1.0, 0, 3.0, 1.2, 1.45, 0.45, "teal")
    k.blob(-0.9, 0.2, 2.5, 1.1, 1.45, 0.4, "leaf")
    k.blob(0.2, 0, 3.9, 1.3, 1.45, 0.45, "teal")
