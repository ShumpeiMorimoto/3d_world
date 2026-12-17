from your_package.bl.coded.fine._street_parts import strut
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("roof_tank", "prop", (3.0, 3.0, 4.6), grade="fine")

BODY = [
    (0.0, 2.3),
    (1.2, 2.3),
    (1.3, 2.42),
    (1.3, 3.0),
    (1.36, 3.04),
    (1.36, 3.12),
    (1.3, 3.16),
    (1.3, 4.05),
    (0.6, 4.45),
    (0.0, 4.55),
]


def build(k: Kit) -> None:
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 1.15, sy * 1.15, 0, 0.14, 0.14, 2.2, "steel")
    strut(k, "xz", -1.18, -1.12, (-1.15, 0.3), (1.15, 2.1), 0.06, "steel")
    for s in (-1, 1):
        k.box(0, s * 1.15, 2.2, 2.7, 0.14, 0.12, "graphite")
        k.box(s * 1.15, 0, 2.2, 0.14, 2.7, 0.12, "graphite")
    k.lathe(BODY, "silver", seg=8)
    k.box(0.1, 1.4, 0.2, 0.06, 0.06, 4.0, "steel")
    k.box(0.5, 1.4, 0.2, 0.06, 0.06, 4.0, "steel")
    for z in (0.5, 1.3, 2.1):
        k.box(0.3, 1.4, z, 0.4, 0.04, 0.04, "steel")
