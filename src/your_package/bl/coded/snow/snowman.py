from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("snowman", "prop", (1.9, 1.1, 1.9))


def build(k: Kit) -> None:
    k.blob(0, 0, 0.5, 0.55, 0.55, 0.5, "snow", sub=2)
    k.blob(0, 0, 1.15, 0.42, 0.42, 0.4, "snow", sub=2)
    k.blob(0, 0, 1.65, 0.3, 0.3, 0.28, "snow", sub=2)
    k.cyl(0, 0, 1.72, 0.2, 0.2, "char", seg=8)
    k.cyl(0, 0, 1.72, 0.32, 0.04, "char", seg=8)
    k.cyl(0, 0, 1.42, 0.34, 0.1, "red", seg=8)
    k.box(0.4, 0.0, 1.45, 0.1, 0.3, 0.1, "red")
    k.box(0, -0.28, 1.62, 0.06, 0.3, 0.06, "orange")
    for sx in (-1, 1):
        k.box(sx * 0.1, -0.26, 1.7, 0.06, 0.04, 0.06, "char")
    for z in (0.9, 1.15):
        k.box(0, -0.4, z, 0.07, 0.04, 0.07, "char")
    for s in (-1, 1):
        k.extrude(
            [(0.35, 1.1), (0.4, 1.15), (0.95, 1.4), (0.9, 1.3)],
            "xz",
            -0.03,
            0.03,
            "log",
            rz=0.0 if s > 0 else 3.1416,
        )
