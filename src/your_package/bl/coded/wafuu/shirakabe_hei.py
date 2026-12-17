from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("shirakabe_hei", "structure", (4.0, 0.55, 2.45), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 4.0, 0.45, 0.4, "gray", bevel=0.03)
    k.box(0, 0, 0.4, 3.8, 0.32, 1.7, "white", bevel=0.03)
    gable_roof(k, 0, 0, 2.1, 0.3, 3.76, 0.3, "kawara", over=0.12, thick=0.1, ridge="x")
