import math

from your_package.bl.coded.jungle._green import lump
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("flower_patch", "plant", (1.4, 1.46, 0.9))
HEADS = ("red", "purple", "yellow", "red")


def build(k: Kit) -> None:
    lump(k, 51, (1.4, 1.4, 0.35), (0, 0, 0), ("palm_hi", "palm", "palm"), 12)
    for i in range(8):
        a = 2.4 * i
        r = 0.25 + 0.5 * ((i * 5) % 4) / 3
        x, y, h = r * math.cos(a), r * math.sin(a), 0.5 + 0.1 * (i % 4)
        k.cyl(x, y, 0.1, 0.02, h - 0.1, "palm", seg=6)
        k.cyl(x, y, h, 0.1, 0.1, HEADS[i % 4], seg=6, r2=0.05)
