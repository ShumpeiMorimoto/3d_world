import math

from your_package.bl.coded.jungle._green import frond, trunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("palm_jungle", "plant", (5.6, 5.6, 8.0))


def build(k: Kit) -> None:
    trunk(k, 6.6, 0.28, 0.2, 5, ("driftwood", "log"), seg=6)
    for i in range(8):
        frond(
            k,
            0,
            0,
            6.8,
            2 * math.pi * i / 8,
            2.8 + 0.2 * (i % 2),
            "palm_hi" if i % 2 else "palm",
            0.36,
            0.5,
        )
    for i in range(3):
        a = 2.1 * i
        k.cyl(0.22 * math.cos(a), 0.22 * math.sin(a), 6.4, 0.12, 0.2, "olive", seg=6)
