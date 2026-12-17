from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("lantern", "prop", (0.4, 0.4, 0.7))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.36, 0.36, 0.08, "log")
    k.box(0, 0, 0.08, 0.28, 0.28, 0.38, "yellow")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 0.15, sy * 0.15, 0.08, 0.05, 0.05, 0.4, "log")
    k.box(0, 0, 0.46, 0.4, 0.4, 0.07, "log", top=(0.2, 0.2))
    k.cyl(0, 0, 0.55, 0.14, 0.14, "char", seg=6, axis="x", r2=0.14)
