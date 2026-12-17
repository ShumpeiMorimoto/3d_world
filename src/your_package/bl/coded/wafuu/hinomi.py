from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import hip_roof
from your_package.bl.coded.shapes_sides import band, openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("hinomi", "building", (2.7, 2.7, 8.5))


def build(k: Kit) -> None:
    for x in (-0.8, 0.8):
        for y in (-0.8, 0.8):
            k.cyl(x, y, 0, 0.13, 6.1, "dbrown", seg=8, r2=0.1)
    for z in (1.5, 3.5):
        for s in (-0.8, 0.8):
            k.box(0, s, z, 1.6, 0.08, 0.1, "brown")
            k.box(s, 0, z + 0.1, 0.08, 1.6, 0.1, "brown")
    k.box(0, 0, 6.0, 1.9, 1.9, 0.15, "brown", bevel=0.03)
    for s in (-0.9, 0.9):
        k.box(0, s, 6.15, 1.9, 0.08, 0.7, "dbrown")
        k.box(s, 0, 6.15, 0.08, 1.9, 0.7, "dbrown")
    for x in (-0.8, 0.8):
        for y in (-0.8, 0.8):
            k.box(x, y, 6.15, 0.12, 0.12, 1.35, "dbrown")
    k.cyl(0, 0, 6.3, 0.2, 0.3, "gray", seg=8)
    hip_roof(k, 0, 0, 7.5, 1.8, 1.8, 1.0, "kawara", over=0.45)
    for i in range(8):
        k.box(-1.0, -0.9, 0.6 + i * 0.7, 0.35, 0.05, 0.06, "tan")
    k.box(0, 0, 0, 1.3, 1.3, 2.0, "white")
    for side, plane in (("front", -0.65), ("back", 0.65), ("left", -0.65), ("right", 0.65)):
        openings(k, side, plane, [0.0], 0.0, 0.5, 1.4, "dbrown", "tan")
        band(k, side, plane, 1.3, 1.7, 0.2, "dbrown")
