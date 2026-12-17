import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("gold_pile", "prop", (1.17, 1.07, 0.52))


def build(k: Kit) -> None:
    k.hull(
        rock_points(70, (1.1, 0.9, 0.5), 22, rough=0.25), "yellow", "orange", "brown", at=(0, 0, 0)
    )
    for i in range(7):
        a = 2.4 * i
        k.cyl(
            0.55 * math.cos(a) * 0.9,
            0.5 * math.sin(a) * 0.9,
            0.0,
            0.1,
            0.03 + 0.02 * (i % 3),
            "yellow",
            seg=8,
        )
    k.cyl(0.35, -0.2, 0.4, 0.1, 0.12, "orange", seg=8, r2=0.14)
    k.box(-0.3, -0.1, 0.4, 0.14, 0.1, 0.1, "red")
