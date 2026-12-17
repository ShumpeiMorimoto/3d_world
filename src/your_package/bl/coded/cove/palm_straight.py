import math

from your_package.bl.coded.cove._palm import frond
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("palm_straight", "plant", (5.6, 5.6, 8.0))


def build(k: Kit) -> None:
    for i in range(6):
        k.cyl(
            0,
            0,
            1.2 * i,
            0.34 - 0.03 * i,
            1.2,
            "driftwood" if i % 2 else "dbrown",
            seg=6,
            r2=0.34 - 0.03 * (i + 1),
        )
    k.cyl(0, 0, 7.2, 0.3, 0.3, "moss", seg=6)
    for i in range(7):
        frond(
            k,
            0,
            0,
            7.45,
            2 * math.pi * i / 7 + 0.2,
            2.7,
            "palm_hi" if i % 2 else "palm",
            0.12 * (i % 2),
        )
    for i in range(2):
        k.cyl(0.3 * (1 - 2 * i), 0.1, 6.85, 0.14, 0.3, "dbrown", seg=6)
