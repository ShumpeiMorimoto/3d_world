from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof, lattice
from your_package.bl.coded.spec import Spec

SPEC = Spec("machiya_a", "building", (6.3, 10.0, 7.0))
FRONT = -4.5


def build(k: Kit) -> None:
    k.box(0, 0, 0, 5.4, 9.0, 3.0, "brown", bevel=0.04)
    k.box(0, 0, 3.0, 5.2, 8.8, 2.4, "white", bevel=0.04)
    k.box(0, FRONT - 0.03, 2.85, 5.5, 0.14, 0.22, "dbrown")
    k.extrude([(FRONT, 3.45), (-5.1, 3.05), (-5.1, 2.9), (FRONT, 3.3)], "yz", -2.9, 2.9, "char")
    k.box(1.2, FRONT - 0.02, 0, 1.3, 0.06, 2.0, "tan")
    k.box(1.2, FRONT - 0.1, 1.15, 1.1, 0.03, 0.85, "blue")
    lattice(k, -1.1, FRONT - 0.04, 0.45, 2.8, 2.15, "dbrown", bars=8, back="char")
    lattice(k, 2.3, FRONT - 0.04, 0.45, 0.7, 2.15, "dbrown", bars=3, back="char")
    for x in (-1.3, 1.3):
        k.box(x, FRONT + 0.1 - 0.12, 3.75, 1.0, 0.06, 0.5, "char")
    gable_roof(
        k,
        0,
        0,
        5.4,
        9.0,
        5.4,
        1.6,
        "kawara",
        over=0.45,
        curve=1.5,
        ridge="x",
        ridge_color="gray",
        wall_color="white",
    )
