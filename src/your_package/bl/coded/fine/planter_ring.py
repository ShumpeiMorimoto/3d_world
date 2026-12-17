import math
import random

from your_package.bl.coded.fine._tree_crown import Lump, lump
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("planter_ring", "prop", (2.4, 2.4, 1.5), symmetric=False, grade="fine")

LUMPS = (
    Lump((0.0, 0.0, 1.0), 0.8, flat=0.85, parts=6, spread=0.7),
    Lump((0.7, 0.25, 0.8), 0.5, flat=0.8, parts=2, spread=0.6),
    Lump((-0.5, 0.6, 0.8), 0.5, flat=0.8, parts=2, spread=0.6),
    Lump((-0.25, -0.7, 0.78), 0.48, flat=0.8, parts=2, spread=0.6),
)


def build(k: Kit) -> None:
    k.lathe([(0, 0), (1.24, 0), (1.24, 0.07), (1.2, 0.07), (1.2, 0.36), (0, 0.36)], "stone", seg=16)
    k.lathe([(0, 0.36), (1.23, 0.36), (1.23, 0.43), (0, 0.43)], "curb", seg=16)
    k.lathe([(0, 0.41), (1.0, 0.42), (0, 0.58)], "dbrown", seg=16)
    for i in range(12):
        a = math.tau * i / 12 + math.pi / 12
        k.box(1.2 * math.cos(a), 1.2 * math.sin(a), 0.02, 0.04, 0.03, 0.34, "rock_dk", rz=a)
    for i in range(7):
        a = math.tau * i / 7 + 0.3
        k.box(0.86 * math.cos(a), 0.86 * math.sin(a), 0.44, 0.08, 0.08, 0.08, "pink", rz=a)
    rng = random.Random(7)
    for lp in LUMPS:
        lump(k, rng, lp)
