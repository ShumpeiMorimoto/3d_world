from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("ido", "structure", (2.2, 1.6, 2.4), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.7, 0.8, "gray", seg=12)
    k.cyl(0, 0, 0.78, 0.5, 0.04, "char", seg=12)
    for s in (-1, 1):
        k.box(s * 0.75, 0, 0, 0.14, 0.14, 1.95, "dbrown")
    k.box(0, 0, 1.4, 1.6, 0.1, 0.12, "dbrown")
    k.cyl(0, 0, 1.0, 0.03, 0.4, "char", seg=6)
    k.cyl(0, 0, 0.7, 0.15, 0.3, "brown", seg=8)
    gable_roof(k, 0, 0, 1.9, 1.2, 1.8, 0.5, "kawara", over=0.2, thick=0.1, ridge="x")
