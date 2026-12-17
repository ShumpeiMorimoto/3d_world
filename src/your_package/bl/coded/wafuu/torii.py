from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("torii", "prop", (5.2, 0.55, 3.95), symmetric=True)


def build(k: Kit) -> None:
    for s in (-1, 1):
        x = s * 1.5
        k.cyl(x, 0, 0, 0.27, 0.14, "gray", seg=8)
        k.cyl(x, 0, 0.14, 0.19, 3.36, "red", seg=10, r2=0.16)
        k.cyl(x, 0, 0.14, 0.205, 0.22, "char", seg=10)
    k.box(0, 0, 2.55, 3.7, 0.15, 0.2, "red", bevel=0.02)
    k.box(0, 0, 2.77, 0.5, 0.1, 0.62, "char", bevel=0.02)
    k.box(0, 0, 3.4, 4.1, 0.34, 0.14, "red", bevel=0.02)
    pts = [
        (-2.45, 3.54),
        (-1.6, 3.54),
        (1.6, 3.54),
        (2.45, 3.54),
        (2.6, 3.95),
        (1.2, 3.79),
        (-1.2, 3.79),
        (-2.6, 3.95),
    ]
    k.extrude(pts, "xz", -0.26, 0.26, "char")
