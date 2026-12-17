import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("wreck_hull", "ship", (5.6, 9.0, 4.0))
ZC = 2.8


def rib(y: float, hl: float, hr: float, color: str, k: Kit) -> None:
    out, inn = 2.8, 2.5
    arc = [math.pi * (1 + i / 6) for i in range(7)]
    outer = (
        [(-out, hl)]
        + [(out * math.cos(a), ZC + out * math.sin(a) * 0.95) for a in arc]
        + [(out, hr)]
    )
    inner = (
        [(-inn, hl)]
        + [(inn * math.cos(a), ZC + inn * math.sin(a) * 0.95 + 0.05) for a in arc]
        + [(inn, hr)]
    )
    k.extrude(outer + inner[::-1], "xz", y - 0.12, y + 0.12, color)


def build(k: Kit) -> None:
    k.box(0, 0, 0.0, 0.6, 9.0, 0.5, "dbrown")
    heights = [(2.9, 3.4), (3.6, 2.2), (2.9, 4.0), (1.8, 3.4), (3.3, 2.5), (2.2, 3.0)]
    for i, (hl, hr) in enumerate(heights):
        rib(-4.2 + 1.68 * i, hl, hr, "dbrown" if i % 2 else "driftwood", k)
    for z, x0, y0, ln in (
        (0.8, 2.3, -3.0, 6.0),
        (1.5, 2.55, -2.0, 4.5),
        (2.2, -2.6, 0.0, 4.4),
        (1.1, -2.2, -3.5, 7.0),
    ):
        k.box(x0 - (0.0 if x0 > 0 else 0.0), y0 + ln / 2 - 0.2, z, 0.12, ln, 0.5, "plank")
    k.box(0, 3.8, 0.4, 1.0, 1.0, 1.4, "dbrown", rz=0.3)
    k.cyl(0.3, -1.0, 0.4, 0.28, 3.0, "dbrown", seg=8)
    k.box(-0.6, 1.8, 1.6, 0.2, 3.4, 0.2, "driftwood", rz=0.25)
    k.blob(0, 0, 0.45, 2.8, 4.6, 0.45, "sand")
    k.blob(-1.2, 2.6, 0.5, 0.9, 1.2, 0.3, "moss")
