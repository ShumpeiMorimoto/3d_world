import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("campfire", "prop", (1.4, 1.4, 0.8))


def build(k: Kit) -> None:
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.box(
            0.6 * math.cos(a),
            0.6 * math.sin(a),
            0,
            0.3,
            0.3,
            0.22,
            "stone" if i % 2 else "rock_dk",
            rz=a,
        )
    k.cyl(0, 0, 0, 0.5, 0.06, "char", seg=10)
    for rz in (0.0, 1.05, 2.1):
        k.box(0, 0, 0.1, 1.0, 0.14, 0.14, "dbrown", rz=rz)
    k.cyl(0, 0, 0.2, 0.28, 0.6, "orange", seg=6, r2=0.03)
    k.cyl(0.1, 0.05, 0.2, 0.15, 0.55, "yellow", seg=6, r2=0.02)
