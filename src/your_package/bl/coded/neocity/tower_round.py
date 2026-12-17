import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tower_round", "tower", (14.4, 14.4, 58.0))
RADII = (6.0, 5.2, 4.6, 5.2, 6.0, 5.0)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 7.2, 3.6, "steel", seg=16)
    k.cyl(0, 0, 3.6, 4.2, 44.0, "pearl", seg=16)
    z = 3.6
    for i in range(5):
        r1, r2 = RADII[i], RADII[i + 1]
        mid = r1 + (r2 - r1) * 5.0 / 8.2
        k.cyl(0, 0, z, r1 + 0.12, 5.0, "glass", seg=16, r2=mid + 0.12)
        k.cyl(0, 0, z + 5.0, mid + 0.3, 3.2, "pearl", seg=16, r2=r2 + 0.3)
        k.cyl(0, 0, z + 8.2, r2 + 0.4, 0.4, "silver", seg=16)
        z += 8.6
    k.cyl(0, 0, z, 5.2, 0.5, "cyan", seg=16)
    k.cyl(0, 0, z + 0.5, 0.2, 11.0, "steel", seg=8)
    for i in range(16):
        a = math.radians(11.25 + 22.5 * i)
        if math.sin(a) < -0.75 and abs(math.cos(a)) < 0.5:
            continue
        k.box(
            7.1 * math.cos(a),
            7.1 * math.sin(a),
            0.5,
            2.3,
            0.12,
            1.9,
            "glass_dk",
            rz=a - math.pi / 2,
        )
    k.box(0, -7.15, 0, 3.2, 0.3, 2.6, "graphite")
    k.box(0, -7.3, 0.1, 2.8, 0.08, 2.4, "glass_dk")
    k.cyl(0, 0, 3.6, 7.0, 0.3, "lime", seg=16)
