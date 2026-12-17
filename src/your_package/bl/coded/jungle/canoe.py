import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("canoe", "prop", (4.0, 1.2, 0.5))
PLAN = [(-2.0, 0.0), (-1.4, 0.4), (0.0, 0.46), (1.4, 0.4), (2.0, 0.0)]


def build(k: Kit) -> None:
    k.extrude(PLAN + [(x, -y) for x, y in reversed(PLAN[1:-1])], "xy", 0.0, 0.1, "log")
    for s in (-1, 1):
        for z0, color, out in ((0.1, "plank", 0.0), (0.3, "driftwood", 0.05)):
            for (xa, ya), (xb, yb) in zip(PLAN, PLAN[1:], strict=False):
                ya, yb = s * (abs(ya) + out), s * (abs(yb) + out)
                ln = math.hypot(xb - xa, yb - ya)
                k.box(
                    (xa + xb) / 2,
                    (ya + yb) / 2,
                    z0,
                    ln + 0.05,
                    0.1,
                    0.2,
                    color,
                    rz=math.atan2(yb - ya, xb - xa),
                )
    for x in (-0.6, 0.7):
        k.box(x, 0, 0.35, 0.1, 0.8, 0.07, "log")
    k.cyl(0.2, 0.2, 0.12, 0.025, 1.8, "log", seg=6, axis="x", rz=0.3)
    k.box(1.2, 0.5, 0.1, 0.3, 0.12, 0.03, "red")
