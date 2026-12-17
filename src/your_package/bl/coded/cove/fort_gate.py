from your_package.bl.coded.cove._masonry import joints
from your_package.bl.coded.cove._parts import laps, windows
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("fort_gate", "building", (10.2, 6.2, 10.8))


def build(k: Kit) -> None:
    for s in (-1, 1):
        k.box(s * 3.4, 0, 0, 3.2, 6.0, 7.0, "stone")
        laps(k, 3.2, 6.0, 0, 7.0, "rock_dk", 2, x=s * 3.4)
        k.box(s * 3.4, 0, 0, 3.4, 6.2, 0.8, "ochre")
        joints(k, 3.2, 6.0, 0.8, 6.2, 4, 1.6, "rock_dk", "fb", x=s * 3.4)
    k.box(0, 0, 4.2, 10.0, 6.0, 2.8, "stone")
    laps(k, 10.0, 6.0, 4.2, 2.8, "rock_dk", 1)
    for s in (-1, 1):
        k.extrude([(s * 1.8, 3.4), (s * 1.8, 4.2), (s * 0.8, 4.2)], "xz", -3.0, 3.0, "rock_dk")
    windows(k, 10.0, 6.0, 4.6, "rock_dk", "char", 3, 2, ww=0.5, wh=1.2)
    for side, plane in (("left", -5.0), ("right", 5.0)):
        openings(k, side, plane, [0.0], 0.0, 1.4, 2.4, "dbrown", "brown")
        openings(k, side, plane, [-1.6, 1.6], 1.6, 0.6, 1.2, "rock_dk", "char")
    for i in range(7):
        x = -4.3 + 8.6 * i / 6
        for y in (-2.8, 2.8):
            k.box(x, y, 7.0, 0.8, 0.4, 0.8, "stone")
    for i in range(1, 5):
        for s in (-1, 1):
            k.box(s * 4.8, -3.0 + 1.2 * i, 7.0, 0.4, 0.8, 0.8, "stone")
    for s in (-1, 1):
        k.box(s * 0.85, 0.5, 0, 1.6, 0.18, 3.7, "dbrown")
        for z in (0.7, 2.6):
            k.box(s * 0.85, 0.38, z, 1.62, 0.06, 0.18, "char")
    for i in range(-3, 4):
        k.box(i * 0.5, -1.0, 0, 0.12, 0.12, 4.2, "char")
    for z in (1.0, 2.2, 3.4):
        k.box(0, -1.0, z, 1.8 + 0.4, 0.12, 0.12, "char")
    k.cyl(-4.0, 0, 7.0, 0.1, 3.8, "dbrown", seg=6)
    k.box(-3.3, 0, 9.6, 1.4, 0.06, 1.0, "red")
    k.box(-3.3, 0, 9.9, 1.4, 0.07, 0.3, "yellow")
