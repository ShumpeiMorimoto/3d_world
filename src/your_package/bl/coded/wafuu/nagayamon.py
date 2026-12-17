from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof, lattice
from your_package.bl.coded.spec import Spec

SPEC = Spec("nagayamon", "building", (15.0, 5.5, 5.4), symmetric=True)
FRONT = -2.25


def build(k: Kit) -> None:
    for s in (-1, 1):
        k.box(s * 4.35, 0, 0, 5.3, 4.5, 3.6, "white", bevel=0.04)
        k.box(s * 4.35, 0, 0, 5.4, 4.6, 1.0, "char", bevel=0.04)
        lattice(k, s * 4.35, FRONT - 0.04, 1.5, 2.6, 1.5, "dbrown", bars=7, back="char")
        k.box(s * 1.7, 0, 0, 0.4, 0.5, 3.3, "dbrown")
        k.box(s * 0.9, 0, 0, 0.2, 0.2, 3.0, "brown")
    k.box(0, 0, 3.0, 3.8, 4.5, 0.6, "dbrown")
    k.box(0, 0, 3.3, 3.4, 4.2, 0.1, "brown")
    gable_roof(k, 0, 0, 3.6, 4.5, 14.0, 1.6, "kawara", over=0.5, ridge="x", ridge_color="gray")
