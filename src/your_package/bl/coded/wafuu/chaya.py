from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import hip_roof, shoji
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("chaya", "building", (7.2, 6.0, 4.6), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 6.4, 5.0, 0.45, "clay", bevel=0.04)
    k.box(0, -2.9, 0, 4.0, 0.5, 0.45, "tan", bevel=0.04)
    for x in (-2.8, 2.8):
        for y in (-2.0, 2.0):
            k.box(x, y, 0.45, 0.2, 0.2, 2.6, "dbrown")
    k.box(0, 2.0, 0.45, 5.6, 0.2, 2.4, "white")
    for x in (-2.1, 2.1):
        shoji(k, x, 0.0, 0.45, 1.4, 2.0, "dbrown", "cream", along="y")
    k.box(0, -2.0, 2.2, 5.8, 0.18, 0.4, "dbrown")
    for x in (-1.2, 0, 1.2):
        k.box(x, -2.12, 1.2, 0.9, 0.03, 1.0, "blue")
    hip_roof(k, 0, 0, 3.05, 6.0, 4.5, 1.5, "kawara", over=0.6)
    openings(k, "back", 2.1, [-1.8, 1.8], 0.9, 1.2, 1.1, "dbrown", "blue")
    openings(k, "back", 2.1, [0.0], 0.45, 0.9, 1.9, "dbrown", "tan")
    for sx in (-1, 1):
        k.box(sx * 2.85, 0, 0.45, 0.1, 4.0, 0.8, "tan")
        k.box(sx * 2.85, 0, 1.25, 0.14, 4.0, 0.1, "dbrown")
