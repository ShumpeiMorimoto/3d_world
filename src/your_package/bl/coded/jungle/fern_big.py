import math

from your_package.bl.coded.jungle._green import frond
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("fern_big", "plant", (2.79, 3.04, 0.78))
LEAF = ("palm_hi", "palm", "olive")


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.12, 0.3, "log", seg=6)
    for i in range(12):
        frond(k, 0, 0, 0.3 + 0.05 * (i % 3), 2 * math.pi * i / 12, 1.7 + 0.2 * (i % 2), LEAF[i % 3],
              0.3, 0.2, 0.04, 1.8, 0.8)  # fmt: skip
