from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("saisenbako", "prop", (1.2, 0.9, 0.9), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.1, 0.8, 0.7, "dbrown", bevel=0.03)
    k.box(0, 0, 0.7, 1.2, 0.9, 0.08, "brown", bevel=0.02)
    for i in range(5):
        k.box(-0.4 + 0.2 * i, 0, 0.78, 0.12, 0.7, 0.06, "dbrown")
    k.box(0, -0.43, 0.2, 0.6, 0.04, 0.3, "cream")
    k.box(0.0, -0.46, 0.3, 0.1, 0.03, 0.55, "red")
