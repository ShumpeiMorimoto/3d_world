import math

from your_package.bl.coded.cove._palm import frond
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("palm_lean", "plant", (5.39, 5.17, 7.92))


def px(i: float) -> float:
    return 0.25 * i + 0.01 * i * i


def build(k: Kit) -> None:
    for i in range(8):
        k.cyl(
            px(i),
            0,
            0.9 * i,
            0.34 - 0.02 * i,
            0.9,
            "driftwood" if i % 2 else "dbrown",
            seg=6,
            r2=0.34 - 0.02 * (i + 1),
        )
    tx = px(8)
    k.cyl(tx, 0, 7.2, 0.26, 0.25, "moss", seg=6)
    for i in range(6):
        frond(
            k,
            tx,
            0,
            7.4,
            2 * math.pi * i / 6 + 0.4,
            2.6,
            "palm_hi" if i % 2 else "palm",
            0.12 * (i % 2),
        )
    k.cyl(tx + 0.3, 0.1, 6.95, 0.14, 0.3, "dbrown", seg=6)
