from your_package.bl.coded.fine._street_parts import strut
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bike_rack", "structure", (2.4, 1.85, 1.05), grade="fine")


def _bike(k: Kit, x: float, color: str) -> None:
    for y in (-0.62, 0.62):
        k.cyl(x - 0.025, y, 0.33, 0.33, 0.05, "graphite", seg=10, axis="x")
    k.extrude(
        [(0.62, 0.33), (0.12, 0.3), (-0.3, 0.88), (0.3, 0.88)], "yz", x - 0.02, x + 0.02, color
    )
    strut(k, "yz", x - 0.02, x + 0.02, (-0.62, 0.33), (-0.3, 0.95), 0.05, "silver")
    k.tube(
        [(x - 0.25, -0.34, 1.0), (x, -0.32, 1.02), (x + 0.25, -0.34, 1.0)], 0.015, "silver", seg=6
    )
    k.box(x, 0.3, 0.9, 0.12, 0.26, 0.05, "graphite")


def build(k: Kit) -> None:
    for y in (-0.8, 0.8):
        k.box(0, y, 0, 2.4, 0.1, 0.06, "steel")
        wave = [(-1.15 + 2.3 * i / 8, y, 0.06 if i % 2 == 0 else 0.34) for i in range(9)]
        k.tube(wave, 0.022, "silver", seg=6)
    for x, c in ((-0.75, "blue"), (0.0, "red"), (0.75, "teal")):
        _bike(k, x, c)
