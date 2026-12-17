from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import hip_roof, shoji
from your_package.bl.coded.shapes_sides import band, openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("machiya_c", "building", (8.0, 7.0, 4.8), symmetric=True)
FRONT = -3.0


def build(k: Kit) -> None:
    k.box(0, 0, 0, 7.0, 6.0, 3.0, "brown", bevel=0.04)
    for x in (-3.0, -1.0, 1.0, 3.0):
        k.box(x, FRONT - 0.04, 0, 0.18, 0.12, 3.0, "dbrown")
    for x in (-2.0, 0, 2.0):
        shoji(k, x, FRONT - 0.03, 0.4, 1.7, 2.1, "dbrown", "cream", cols=4, rows=3)
    for x in (-1.0, 1.0):
        k.box(x, FRONT - 0.12, 1.6, 0.9, 0.03, 0.9, "blue")
    k.box(0, FRONT - 0.05, 2.7, 7.0, 0.12, 0.3, "dbrown")
    hip_roof(k, 0, 0, 3.0, 7.0, 6.0, 1.8, "kawara", over=0.5)
    openings(k, "back", 3.0, [0.0], 0.0, 1.0, 2.0, "dbrown", "tan")
    openings(k, "back", 3.0, [-2.2, 2.2], 1.1, 1.2, 1.0, "dbrown", "cream")
    for side, plane in (("left", -3.5), ("right", 3.5)):
        openings(k, side, plane, [-1.3, 1.3], 1.1, 1.2, 1.0, "dbrown", "cream")
        band(k, side, plane, 6.0, 2.7, 0.3, "dbrown")
    band(k, "back", 3.0, 7.0, 2.7, 0.3, "dbrown")
