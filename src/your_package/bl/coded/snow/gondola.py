from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("gondola", "vehicle", (2.0, 1.7, 3.6))


def build(k: Kit) -> None:
    k.box(0, 0, 0.1, 1.9, 1.5, 0.8, "red", bevel=0.06)
    k.box(0, 0, 0.9, 1.9, 1.5, 1.1, "glass", bevel=0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 0.93, sy * 0.73, 0.85, 0.14, 0.14, 1.2, "char")
    for sx in (-1, 0, 1):
        k.box(sx * 0.93, 0, 0.85, 0.1, 1.5, 0.1, "char")
    k.box(0, 0, 0.9, 0.05, 1.52, 1.1, "char")
    k.box(0, 0, 0.0, 2.0, 1.6, 0.14, "char")
    k.box(0, 0, 2.0, 2.1, 1.7, 0.16, "char", bevel=0.04)
    k.box(0, 0, 2.16, 1.9, 1.5, 0.14, "snow", top=(1.5, 1.2))
    k.box(0, 0, 2.16, 0.14, 0.14, 1.0, "char")
    k.box(0, 0, 3.0, 0.5, 0.5, 0.3, "red")
    k.box(0, 0, 3.3, 0.9, 0.3, 0.3, "char")
    k.box(0, 0.0, 0.0, 0.4, 0.4, 0.05, "yellow")
