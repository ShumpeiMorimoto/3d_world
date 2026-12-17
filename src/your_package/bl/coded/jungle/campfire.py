import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("campfire", "prop", (1.61, 1.5, 0.9))


def build(k: Kit) -> None:
    for i in range(6):
        a = 2 * math.pi * i / 6
        k.hull(
            rock_points(60 + i, (0.36, 0.3, 0.26), 8),
            "ruin_warm",
            "ruin_warm",
            "ruin_dk",
            at=(0.55 * math.cos(a), 0.55 * math.sin(a), 0),
        )
    for a in (0.3, 1.9):
        k.cyl(0, 0, 0.12, 0.08, 0.9, "log", seg=6, axis="x", rz=a)
    k.cyl(0, 0, 0.1, 0.22, 0.4, "red", seg=6, r2=0.05)
    k.cyl(0, 0, 0.1, 0.14, 0.62, "orange", seg=6, r2=0.0)
    k.cyl(0, 0, 0.1, 0.07, 0.8, "yellow", seg=6, r2=0.0)
