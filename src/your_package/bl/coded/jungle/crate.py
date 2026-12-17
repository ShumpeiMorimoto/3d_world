from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("crate", "prop", (1.0, 0.8, 0.8))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.0, 0.8, 0.8, "plank", bevel=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 0.46, sy * 0.36, 0, 0.1, 0.1, 0.8, "log")
    for z in (0.0, 0.7):
        k.box(0, 0, z, 1.02, 0.82, 0.1, "log")
    k.box(0, -0.405, 0.3, 0.5, 0.02, 0.2, "red")
    k.box(0.405, 0, 0.3, 0.02, 0.4, 0.2, "red")
