import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("planter_ring", "prop", (2.4, 2.4, 1.5))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 1.2, 0.42, "stone", seg=14)
    k.cyl(0, 0, 0.42, 1.0, 0.06, "dbrown", seg=14)
    for i, (r, s, h) in enumerate(
        ((0.0, 1.7, 1.1), (0.7, 1.3, 0.8), (0.7, 1.4, 0.7), (0.7, 1.2, 0.75))
    ):
        a = math.radians(70 * i)
        pts = rock_points(5 + i, (s, s, h), 14, rough=0.3)
        k.hull(pts, "palm_hi", "palm", "palm", at=(r * math.cos(a), r * math.sin(a), 0.46))
    for i in range(5):
        a = math.radians(30 + 72 * i)
        k.box(0.8 * math.cos(a), 0.8 * math.sin(a), 0.5, 0.12, 0.12, 0.22, "pink")
