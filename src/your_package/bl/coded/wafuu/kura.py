from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("kura", "building", (5.6, 6.6, 5.85), symmetric=True)
FRONT = -2.8


def build(k: Kit) -> None:
    k.box(0, 0, 0, 4.7, 5.7, 1.2, "char", bevel=0.04)
    for i in range(8):
        k.box(-2.0 + i * 0.57, FRONT - 0.02, 0.15, 0.05, 0.04, 0.9, "white")
    k.box(0, 0, 1.2, 4.6, 5.6, 3.0, "white", bevel=0.04)
    k.box(0, FRONT - 0.05, 1.2, 1.9, 0.14, 2.3, "gray")
    k.box(0, FRONT - 0.1, 1.3, 1.6, 0.06, 2.1, "char")
    k.box(0, FRONT - 0.1, 3.5, 0.9, 0.06, 0.5, "char")
    k.box(0, FRONT - 0.05, 3.6, 1.1, 0.1, 0.1, "gray")
    gable_roof(
        k,
        0,
        0,
        4.2,
        4.6,
        5.6,
        1.5,
        "kawara",
        over=0.5,
        thick=0.2,
        ridge="y",
        ridge_color="gray",
        wall_color="white",
    )
