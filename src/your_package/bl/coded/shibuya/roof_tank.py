from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import strut
from your_package.bl.coded.spec import Spec

SPEC = Spec("roof_tank", "prop", (3.0, 3.0, 4.6))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 1.15, sy * 1.15, 0, 0.14, 0.14, 2.2, "steel")
    for s in (-1, 1):
        for a, b in (((-1.15, 0.2), (1.15, 2.1)), ((1.15, 0.2), (-1.15, 2.1))):
            strut(k, "xz", s * 1.15 - 0.03, s * 1.15 + 0.03, a, b, 0.06, "steel")
    k.box(0, 0, 2.2, 2.7, 2.7, 0.14, "graphite")
    k.cyl(0, 0, 2.34, 1.3, 1.9, "silver", seg=12)
    k.cyl(0, 0, 4.24, 1.3, 0.35, "pearl", seg=12, r2=0.3)
    k.cyl(0, 0, 3.0, 1.34, 0.12, "steel", seg=12)
    k.box(0.0, 1.45, 0.2, 0.06, 0.06, 2.4, "steel")
    k.box(0.5, 1.45, 0.2, 0.06, 0.06, 2.4, "steel")
    for i in range(6):
        k.box(0.25, 1.45, 0.4 + 0.4 * i, 0.5, 0.05, 0.05, "steel")
