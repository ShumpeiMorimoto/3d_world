from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("ski_rack", "prop", (1.5, 0.8, 1.95))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 0.7, 0.4, 0, 0.1, 0.1, 1.3, "log")
        k.box(sx * 0.7, 0.2, 0, 0.1, 0.5, 0.08, "log")
    k.box(0, 0.4, 1.2, 1.5, 0.08, 0.1, "log")
    k.box(0, 0.4, 1.3, 1.5, 0.12, 0.05, "snow")
    for x, c in ((-0.4, "red"), (-0.25, "red"), (0.15, "blue"), (0.3, "blue")):
        k.extrude(
            [(-0.1, 0.0), (0.0, 0.0), (0.45, 1.95), (0.34, 1.95)], "yz", x - 0.04, x + 0.04, c
        )
    for x in (-0.05, 0.5):
        k.extrude(
            [(0.0, 0.0), (0.04, 0.0), (0.42, 1.5), (0.38, 1.5)], "yz", x - 0.015, x + 0.015, "char"
        )
    k.box(0, -0.1, 0, 1.4, 0.5, 0.14, "snow")
