from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("andon", "prop", (0.66, 0.66, 1.15), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.6, 0.6, 0.12, "brown", bevel=0.02)
    k.box(0, 0, 0.12, 0.46, 0.46, 0.75, "white")
    for x in (-0.23, 0.23):
        for y in (-0.23, 0.23):
            k.box(x, y, 0.12, 0.06, 0.06, 0.75, "brown")
    k.box(0, 0, 0.87, 0.66, 0.66, 0.22, "char", top=(0.1, 0.1))
    k.cyl(0, 0, 1.09, 0.04, 0.06, "char", seg=6)
    k.box(0, -0.24, 0.35, 0.2, 0.02, 0.4, "red")
