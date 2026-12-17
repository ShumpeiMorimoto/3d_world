from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof, lattice, shoji
from your_package.bl.coded.spec import Spec

SPEC = Spec("machiya_b", "building", (6.7, 10.0, 7.2), symmetric=True)
FRONT = -4.5


def build(k: Kit) -> None:
    k.box(0, 0, 0, 6.0, 9.0, 3.0, "brown", bevel=0.04)
    k.box(0, 0, 3.0, 5.8, 8.8, 2.2, "white", bevel=0.04)
    k.box(0, FRONT - 0.03, 2.85, 6.1, 0.14, 0.22, "dbrown")
    k.extrude([(FRONT, 3.45), (-5.1, 3.05), (-5.1, 2.9), (FRONT, 3.3)], "yz", -3.0, 3.0, "kawara")
    k.box(0, FRONT - 0.02, 0, 1.2, 0.06, 2.0, "tan")
    k.box(0, FRONT - 0.1, 1.15, 1.0, 0.03, 0.85, "blue")
    for s in (-1, 1):
        lattice(k, s * 1.85, FRONT - 0.04, 0.45, 2.3, 2.15, "dbrown", bars=7, back="kawara")
    for x in (-2.9, -0.7, 0.7, 2.9):
        k.box(x, FRONT - 0.05, 0, 0.2, 0.1, 3.0, "dbrown")
    for x in (-1.8, 0, 1.8):
        shoji(k, x, -4.43, 3.4, 1.2, 1.4, "dbrown", "cream")
    gable_roof(
        k,
        0,
        0,
        5.2,
        5.8,
        8.8,
        1.9,
        "kawara",
        over=0.45,
        curve=1.5,
        ridge="y",
        ridge_color="gray",
        wall_color="white",
    )
