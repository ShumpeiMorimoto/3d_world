from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("stairs_slope", "structure", (2.3, 3.2, 2.7))


def build(k: Kit) -> None:
    n, run, rise = 8, 0.4, 0.22
    for i in range(n):
        y = -1.6 + run / 2 + i * run
        k.box(0, y, 0, 1.8, run, (i + 1) * rise, "stone" if i % 2 else "rock_dk", bevel=0.03)
        if i % 3 != 1:
            k.box(0.1, y, (i + 1) * rise, 1.5, run * 0.85, 0.06, "snow")
    for sx in (-1, 1):
        k.extrude(
            [(-1.6, 0.8), (-1.6, 0.92), (1.6, 2.7), (1.6, 2.58)],
            "yz",
            sx * 1.05 - 0.04,
            sx * 1.05 + 0.04,
            "log",
        )
        for y, z in ((-1.4, 0.22), (-0.2, 0.88), (1.4, 1.76)):
            k.box(sx * 1.05, y, z, 0.12, 0.12, 0.95, "log")
