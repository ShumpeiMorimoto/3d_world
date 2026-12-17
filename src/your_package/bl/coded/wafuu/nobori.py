from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("nobori", "prop", (2.36, 0.55, 2.85))


def build(k: Kit) -> None:
    k.box(0, 0, 0.45, 1.3, 0.1, 0.8, "tan", bevel=0.02)
    k.box(0, -0.056, 0.55, 1.1, 0.02, 0.6, "white")
    k.box(0, -0.07, 0.82, 0.7, 0.02, 0.1, "red")
    k.box(0, -0.07, 0.65, 0.45, 0.02, 0.08, "char")
    for sx in (-1, 1):
        k.box(sx * 0.5, 0.1, 0, 0.08, 0.5, 0.45, "tan")
        x = sx * 0.9
        k.cyl(x, 0, 0, 0.2, 0.06, "gray", seg=8)
        k.cyl(x, 0, 0.06, 0.03, 2.75, "char", seg=6)
        k.box(x, 0, 2.7, 0.56, 0.04, 0.04, "char")
        k.box(x, 0, 0.55, 0.3, 0.025, 2.1, "red")
        k.box(x, -0.02, 1.2, 0.18, 0.01, 0.7, "white")
        k.box(x, -0.03, 1.55, 0.1, 0.01, 0.2, "char")
