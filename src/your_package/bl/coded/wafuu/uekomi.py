from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("uekomi", "plant", (2.7, 1.4, 1.2))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 2.5, 0.9, 0.3, "gray", bevel=0.03)
    k.blob(-0.9, 0, 0.5, 0.65, 0.8, 0.5, "leaf")
    k.blob(0, 0, 0.6, 0.75, 0.8, 0.6, "teal")
    k.blob(0.9, 0, 0.5, 0.65, 0.8, 0.5, "leaf")
