from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("chest", "prop", (1.2, 0.8, 0.8))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.2, 0.8, 0.45, "plank", bevel=0.03)
    lid = [(-0.6, 0.45), (-0.5, 0.65), (-0.2, 0.78), (0.2, 0.78), (0.5, 0.65), (0.6, 0.45)]
    k.extrude(lid, "xz", -0.4, 0.4, "dbrown")
    for x in (-0.4, 0.4):
        k.box(x, 0, 0, 0.12, 0.84, 0.45, "yellow")
        k.extrude(
            [(x - 0.06, 0.45), (x - 0.05, 0.65), (x + 0.05, 0.65), (x + 0.06, 0.45)],
            "xz",
            -0.42,
            0.42,
            "yellow",
        )
    k.box(0, -0.42, 0.3, 0.16, 0.06, 0.2, "yellow")
    k.box(0, -0.43, 0.34, 0.06, 0.04, 0.1, "char")
