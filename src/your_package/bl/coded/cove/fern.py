import math

from your_package.bl.coded.cove._palm import frond
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("fern", "plant", (2.33, 2.37, 0.87))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.12, 0.3, "dbrown", seg=6)
    for i in range(9):
        frond(
            k,
            0,
            0,
            0.35 + 0.0,
            2 * math.pi * i / 9,
            1.2,
            "palm_hi" if i % 2 else "palm",
            0.06 * (i % 3),
        )
