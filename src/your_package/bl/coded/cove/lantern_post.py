from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("lantern_post", "prop", (1.2, 0.5, 3.2))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.3, 0.4, "stone", seg=8, r2=0.2)
    k.cyl(0, 0, 0.4, 0.09, 2.7, "dbrown", seg=6)
    k.box(0.4, 0, 2.7, 0.9, 0.1, 0.1, "dbrown")
    k.extrude([(0.1, 2.5), (0.1, 2.7), (0.5, 2.7)], "xz", -0.04, 0.04, "dbrown")
    k.box(0.85, 0, 2.2, 0.3, 0.3, 0.45, "yellow")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(0.85 + sx * 0.15, sy * 0.15, 2.2, 0.05, 0.05, 0.45, "char")
    k.box(0.85, 0, 2.65, 0.4, 0.4, 0.08, "char")
    k.box(0.85, 0, 2.73, 0.2, 0.2, 0.1, "char")
    k.box(0.85, 0, 2.1, 0.34, 0.34, 0.1, "char")
