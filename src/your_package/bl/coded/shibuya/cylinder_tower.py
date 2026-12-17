import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cylinder_tower", "tower", (14.8, 14.8, 48.0))
R = 6.4


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, R + 0.3, 1.0, "graphite", seg=16)
    k.cyl(0, 0, 1.0, R, 40.6, "silver", seg=16)
    for i in range(9):
        z = 1.0 + 4.4 * i
        k.cyl(0, 0, z + 1.4, R + 0.06, 1.7, "steel", seg=16)
        k.cyl(0, 0, z + 3.3, R + 0.1, 0.2, "graphite", seg=16)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        k.box(
            (R + 0.04) * math.cos(a), (R + 0.04) * math.sin(a), 1.0, 0.12, 0.12, 38.0, "graphite",
            rz=a,
        )  # fmt: skip
    for i in range(4):
        a = math.radians(-90 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        k.box((R + 0.15) * c, (R + 0.15) * s, 0.0, 3.8, 0.3, 2.6, "glass_dk", rz=a - math.pi / 2)
        k.box((R + 0.15) * c, (R + 0.15) * s, 0.0, 0.3, 0.34, 2.8, "steel", rz=a - math.pi / 2)
        k.box((R + 0.45) * c, (R + 0.45) * s, 2.9, 5.2, 1.2, 0.25, "graphite", rz=a - math.pi / 2)
        k.box((R + 1.05) * c, (R + 1.05) * s, 3.15, 5.4, 0.1, 0.35, "red", rz=a - math.pi / 2)
    k.cyl(0, 0, 36.2, R + 0.25, 4.6, "red", seg=16)
    for i in range(8):
        a = math.radians(45 * i - 90)
        c, s = math.cos(a), math.sin(a)
        for r, w, z0, h, col in (
            (R + 0.3, 3.6, 36.6, 3.8, "pearl"),
            (R + 0.34, 2.4, 37.0, 1.2, "cyan" if i % 2 else "silver"),
        ):
            k.box(r * c, r * s, z0, w, 0.08, h, col, rz=a - math.pi / 2)
    k.cyl(0, 0, 40.8, R + 0.3, 0.5, "steel", seg=16)
    k.cyl(0, 0, 41.3, 4.8, 2.0, "silver", seg=16)
    k.cyl(0, 0, 43.3, 3.2, 1.2, "pearl", seg=12)
    k.cyl(0, 0, 44.5, 0.16, 3.2, "steel", seg=6)
    k.cyl(0, 0, 47.7, 0.3, 0.3, "red", seg=6)
