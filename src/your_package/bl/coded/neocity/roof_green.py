from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("roof_green", "plant", (6.0, 4.0, 1.4))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 6.0, 4.0, 0.4, "graphite", bevel=0.04)
    k.box(0, 0, 0.4, 5.6, 3.6, 0.3, "mint", bevel=0.08)
    k.blob(-1.5, 0.5, 0.85, 1.0, 0.9, 0.55, "leaf")
    k.blob(1.2, -0.4, 0.85, 0.9, 0.8, 0.5, "green")
    k.blob(0.2, 1.0, 0.8, 0.6, 0.6, 0.4, "leaf")
