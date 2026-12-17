from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("utility_box", "prop", (1.3, 0.55, 1.1), symmetric=True, grade="fine")

FRONT = -0.25


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.3, 0.55, 0.1, "graphite", bevel=0.012)
    shell = [
        (-0.25, 0.1),
        (0.25, 0.1),
        (0.25, 0.95),
        (0.29, 0.95),
        (0.29, 1.03),
        (0.17, 1.1),
        (-0.17, 1.1),
        (-0.29, 1.03),
        (-0.29, 0.95),
        (-0.25, 0.95),
    ]
    k.extrude(shell, "yz", -0.6, 0.6, "gray", bevel=0.012)
    for sx in (-1, 1):
        k.box(sx * 0.3, FRONT - 0.008, 0.16, 0.54, 0.03, 0.76, "silver", bevel=0.008)
        for i in range(5):
            k.box(sx * 0.3, FRONT - 0.026, 0.24 + 0.085 * i, 0.34, 0.016, 0.04, "graphite")
        k.cyl(sx * 0.58, FRONT - 0.01, 0.2, 0.014, 0.18, "steel", seg=6)
        k.cyl(sx * 0.58, FRONT - 0.01, 0.6, 0.014, 0.18, "steel", seg=6)
        k.box(sx * 0.06, FRONT - 0.03, 0.46, 0.035, 0.03, 0.15, "steel", bevel=0.008)
    k.box(0, FRONT - 0.018, 0.1, 0.03, 0.02, 0.9, "graphite")
    k.box(0, FRONT - 0.03, 0.82, 0.2, 0.014, 0.12, "yellow")
