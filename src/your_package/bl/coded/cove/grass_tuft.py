import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("grass_tuft", "plant", (0.66, 0.77, 0.91))


def build(k: Kit) -> None:
    for i in range(11):
        a = 2 * math.pi * i / 11
        r = 0.14 + 0.1 * (i % 3)
        k.box(
            r * math.cos(a),
            r * math.sin(a),
            0,
            0.14,
            0.05,
            0.55 + 0.12 * (i % 4),
            ("palm_hi", "moss", "palm")[i % 3],
            top=(0.0, 0.0),
            rz=a + 1.2,
        )
