from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("hokora", "building", (1.45, 1.35, 1.8), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.2, 1.1, 0.25, "gray", bevel=0.03)
    k.box(0, 0, 0.25, 0.9, 0.8, 0.9, "dbrown", bevel=0.03)
    k.box(0, -0.42, 0.35, 0.5, 0.05, 0.65, "red")
    k.box(0, -0.45, 0.5, 0.3, 0.04, 0.05, "tan")
    openings(k, "back", 0.4, [0.0], 0.38, 0.58, 0.58, "tan", "red")
    for side, plane in (("left", -0.45), ("right", 0.45)):
        openings(k, side, plane, [0.0], 0.38, 0.58, 0.58, "tan", "red")
    gable_roof(
        k, 0, 0, 1.15, 1.0, 0.9, 0.6, "kawara", over=0.22, thick=0.1, ridge="y", ridge_color="gray"
    )
