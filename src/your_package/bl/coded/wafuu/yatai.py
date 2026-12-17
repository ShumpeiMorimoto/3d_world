from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("yatai", "prop", (2.7, 1.7, 2.4))


def build(k: Kit) -> None:
    k.box(0, 0.15, 0, 1.9, 0.8, 0.85, "brown")
    k.box(0, 0.1, 0.85, 2.05, 0.95, 0.06, "tan")
    k.box(0, 0.5, 0.91, 1.9, 0.06, 1.25, "brown")
    for sx in (-1, 1):
        for y in (-0.35, 0.5):
            k.box(sx * 0.98, y, 0.91, 0.07, 0.07, 1.3 + (0.12 if y < 0 else 0.0), "brown")
    k.extrude([(-0.7, 2.12), (0.62, 2.3), (0.62, 2.4), (-0.7, 2.22)], "yz", -1.12, 1.12, "red")
    k.box(0, -0.62, 2.0, 2.3, 0.05, 0.1, "brown")
    for i in range(5):
        k.box((i - 2) * 0.4, -0.66, 1.55, 0.37, 0.025, 0.45, "white" if i % 2 == 0 else "red")
    for sx in (-1, 1):
        k.cyl(sx * 1.2, -0.62, 1.62, 0.15, 0.3, "red", seg=6)
        k.cyl(sx * 1.2, -0.62, 1.92, 0.08, 0.04, "char", seg=6)
        k.cyl(sx * 0.55, -0.1, 0.91, 0.2, 0.24, "char", seg=6)
        k.cyl(sx * 0.55, -0.1, 1.15, 0.21, 0.04, "gray", seg=6)
        k.cyl(sx * 0.45, -0.9, 0, 0.18, 0.45, "brown", seg=6)
        k.cyl(sx * 0.45, -0.9, 0.45, 0.2, 0.04, "tan", seg=6)
    for i in range(2):
        k.box((i - 1) * 0.22 + 0.2, -0.02, 0.91, 0.14, 0.14, 0.1, "white")
