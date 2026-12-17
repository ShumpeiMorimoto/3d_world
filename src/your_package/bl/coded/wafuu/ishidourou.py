from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("ishidourou", "prop", (1.0, 0.87, 1.86), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.36, 0.14, "gray", seg=6)
    k.cyl(0, 0, 0.14, 0.12, 0.62, "gray", seg=6)
    k.cyl(0, 0, 0.76, 0.26, 0.1, "lav", seg=6)
    k.cyl(0, 0, 0.86, 0.14, 0.12, "gray", seg=6)
    k.cyl(0, 0, 0.98, 0.3, 0.1, "gray", seg=6)
    k.box(0, 0, 1.08, 0.3, 0.3, 0.38, "gray", bevel=0.02)
    for sy in (-1, 1):
        k.box(0, sy * 0.15, 1.16, 0.14, 0.03, 0.22, "char")
    for sx in (-1, 1):
        k.box(sx * 0.15, 0, 1.16, 0.03, 0.14, 0.22, "char")
    k.cyl(0, 0, 1.46, 0.5, 0.3, "gray", seg=6, r2=0.08)
    k.cyl(0, 0, 1.76, 0.1, 0.12, "lav", seg=6, r2=0.04)
