from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import irimoya_roof, lattice
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("haiden", "building", (7.6, 6.1, 5.75), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 7.0, 5.0, 0.5, "gray", bevel=0.04)
    for i in range(3):
        k.box(0, -2.75 - i * 0.2, 0, 2.4, 0.5 - i * 0.0, 0.5 - i * 0.17, "gray")
    k.box(0, 0, 0.5, 6.6, 4.6, 0.1, "tan")
    for x in (-3.0, -1.0, 1.0, 3.0):
        for y in (-2.1, 2.1):
            k.cyl(x, y, 0.6, 0.15, 3.0, "red", seg=8)
    k.box(0, 2.1, 0.6, 6.0, 0.15, 2.9, "white")
    for s in (-1, 1):
        lattice(k, s * 2.0, -2.1, 1.0, 1.8, 1.6, "dbrown", bars=5, back="char")
    k.box(0, -2.1, 1.0, 1.6, 0.1, 2.0, "red")
    k.box(0, 0, 3.55, 6.6, 4.6, 0.25, "red")
    irimoya_roof(k, 0, 0, 3.8, 6.4, 4.4, 1.95, "kawara", over=0.6)
    openings(k, "back", 2.175, [-1.9, 1.9], 1.2, 1.2, 1.3, "dbrown", "cream")
    openings(k, "back", 2.175, [0.0], 0.6, 1.0, 2.0, "dbrown", "cream")
    for sx in (-1, 1):
        k.box(sx * 3.05, 0, 0.6, 0.1, 4.2, 0.8, "dbrown")
        k.box(sx * 3.05, 0, 1.4, 0.14, 4.2, 0.1, "red")
