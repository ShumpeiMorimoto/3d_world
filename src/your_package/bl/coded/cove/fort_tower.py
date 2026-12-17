from your_package.bl.coded.cove._masonry import joints, quoins
from your_package.bl.coded.cove._parts import laps, windows
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("fort_tower", "tower", (6.4, 6.4, 15.5))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 5.6, 5.6, 10.4, "stone")
    k.box(0, 0, 0, 5.8, 5.8, 2.2, "ochre")
    laps(k, 5.6, 5.6, 0, 10.4, "rock_dk", 4)
    joints(k, 5.8, 5.8, 0.0, 2.2, 2, 1.45, "rock_dk")
    joints(k, 5.6, 5.6, 2.2, 8.2, 4, 1.4, "rock_dk", "lsb")
    quoins(k, 5.8, 5.8, 2.2, 8.2, 8, 0.5, "ochre")
    k.box(0, 0, 10.4, 6.4, 6.4, 1.2, "rock_dk")
    openings(k, "front", -2.8, [0.0], 0.0, 1.5, 2.5, "dbrown", "brown")
    windows(k, 5.6, 5.6, 5.0, "rock_dk", "char", 1, 1, ww=0.6, wh=1.4)
    windows(k, 5.6, 5.6, 8.0, "rock_dk", "char", 1, 1, ww=0.6, wh=1.4)
    for x in (-2.8, -0.93, 0.93, 2.8):
        for y in (-2.8, 2.8):
            k.box(x, y, 11.6, 0.9, 0.7, 0.9, "stone")
    for y in (-0.93, 0.93):
        for x in (-2.8, 2.8):
            k.box(x, y, 11.6, 0.7, 0.9, 0.9, "stone")
    k.cyl(0, 0, 11.6, 0.08, 3.9, "dbrown", seg=6)
    k.box(0.6, 0, 14.6, 1.2, 0.06, 0.8, "red")
    k.box(0.6, 0, 14.95, 1.2, 0.07, 0.25, "yellow")
