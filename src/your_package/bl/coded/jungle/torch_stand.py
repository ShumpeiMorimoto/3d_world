from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("torch_stand", "prop", (0.4, 0.4, 1.98))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.4, 0.4, 0.15, "ruin_warm")
    k.cyl(0, 0, 0.15, 0.06, 1.4, "log", seg=6)
    k.cyl(0, 0, 1.5, 0.12, 0.25, "ruin_dk", seg=8, r2=0.2)
    k.cyl(0, 0, 1.7, 0.16, 0.18, "red", seg=6, r2=0.04)
    k.cyl(0, 0, 1.72, 0.1, 0.26, "yellow", seg=6, r2=0.0)
