from your_package.bl.coded.cove._frame import a_frame
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import hip_roof
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("watchtower", "tower", (5.2, 5.2, 12.0))


def build(k: Kit) -> None:
    for s in (-1, 1):
        a_frame(k, "xz", s * 2.0, 2.6, 1.8, 0, 7.0, 0.3, "dbrown", "driftwood")
        a_frame(k, "yz", s * 2.0, 2.6, 1.8, 0, 7.0, 0.3, "dbrown", "driftwood")
    k.box(0, 0, 7.0, 4.6, 4.6, 0.3, "plank")
    k.box(0, 0, 7.3, 3.4, 3.4, 1.9, "plank")
    for z in (7.9, 8.6):
        k.box(0, 0, z, 3.5, 3.5, 0.12, "dbrown")
    for side, plane in (("front", -1.7), ("back", 1.7), ("left", -1.7), ("right", 1.7)):
        openings(k, side, plane, [0.0], 7.9, 1.0, 0.9, "dbrown", "char")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 2.2, sy * 2.2, 7.3, 0.14, 0.14, 1.0, "dbrown")
    for s in (-1, 1):
        k.box(0, s * 2.2, 8.2, 4.5, 0.1, 0.1, "dbrown")
        k.box(s * 2.2, 0, 8.2, 0.1, 4.5, 0.1, "dbrown")
    hip_roof(k, 0, 0, 9.2, 3.4, 3.4, 1.5, "thatch", over=0.5)
    k.cyl(0, 0, 10.7, 0.07, 1.3, "dbrown", seg=6)
    k.box(0.5, 0, 11.3, 0.9, 0.05, 0.6, "red")
    for s in (-1, 1):
        k.box(s * 0.35, -2.45, 0, 0.08, 0.1, 7.3, "driftwood")
    for i in range(12):
        k.box(0, -2.45, 0.5 + 0.55 * i, 0.7, 0.07, 0.07, "driftwood")
