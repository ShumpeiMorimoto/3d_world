import math

from your_package.bl.coded.jungle._green import frond
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("banana_plant", "plant", (4.05, 4.16, 2.39))
LEAF = ("palm_hi", "palm", "olive")


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.22, 1.5, "olive", seg=8, r2=0.15)
    for i in range(7):
        a = 2 * math.pi * i / 7
        frond(k, 0.1 * math.cos(a), 0.1 * math.sin(a), 1.4 + 0.1 * (i % 2), a, 2.6, LEAF[i % 3],
              0.7, -0.6, 0.06, 2.8, 0.75)  # fmt: skip
    k.cyl(0.25, 0, 1.0, 0.06, 0.5, "olive", seg=6, axis="x")
    k.box(0.5, 0, 0.7, 0.1, 0.3, 0.3, "yellow")
    k.cyl(0.25, 0.0, 0.2, 0.1, 0.5, "red", seg=6, r2=0.02)
