from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bench", "prop", (1.8, 0.6, 0.85), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0.42, 1.8, 0.55, 0.1, "orange", bevel=0.03)
    for sx in (-1, 1):
        k.box(sx * 0.7, 0, 0, 0.1, 0.5, 0.42, "graphite")
    k.box(0, 0.24, 0.52, 1.8, 0.08, 0.32, "pearl", bevel=0.02)
    k.box(0, 0.19, 0.6, 1.6, 0.03, 0.06, "yellow")
