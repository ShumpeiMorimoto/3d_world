from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("chozuya", "structure", (3.2, 2.5, 2.9), symmetric=False)


def build(k: Kit) -> None:
    for x in (-1.2, 1.2):
        for y in (-0.8, 0.8):
            k.box(x, y, 0, 0.18, 0.18, 2.2, "dbrown")
    k.box(0, 0, 0, 1.6, 1.0, 0.6, "gray", bevel=0.04)
    k.box(0, 0, 0.58, 1.2, 0.6, 0.04, "char")
    k.box(0, 0, 2.0, 2.6, 1.8, 0.2, "brown")
    k.box(0.3, 0, 0.62, 0.8, 0.06, 0.06, "tan")
    gable_roof(
        k, 0, 0, 2.2, 1.9, 2.6, 0.7, "kawara", over=0.3, thick=0.12, ridge="x", ridge_color="gray"
    )
