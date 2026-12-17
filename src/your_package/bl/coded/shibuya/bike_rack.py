from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import strut
from your_package.bl.coded.spec import Spec

SPEC = Spec("bike_rack", "structure", (2.4, 1.85, 1.05))


def bike(k: Kit, x: float, color: str) -> None:
    for y in (-0.62, 0.62):
        k.cyl(x - 0.025, y, 0.33, 0.33, 0.05, "graphite", seg=8, axis="x")
    k.extrude(
        [(0.62, 0.33), (0.1, 0.3), (-0.3, 0.9), (0.3, 0.9)], "yz", x - 0.025, x + 0.025, color
    )
    strut(k, "yz", x - 0.02, x + 0.02, (-0.62, 0.33), (-0.3, 0.98), 0.05, "silver")
    k.box(x, -0.3, 1.0, 0.5, 0.04, 0.05, "silver")
    k.box(x, 0.3, 0.9, 0.12, 0.26, 0.05, "graphite")
    k.box(x, -0.55, 0.66, 0.3, 0.28, 0.2, "steel")


def build(k: Kit) -> None:
    k.box(0, -0.62, 0, 2.4, 0.08, 0.05, "steel")
    k.box(0, 0.62, 0, 2.4, 0.08, 0.05, "steel")
    for x in (-1.15, -0.4, 0.4, 1.15):
        k.box(x, 0, 0, 0.05, 1.3, 0.05, "steel")
    for x, c in ((-0.75, "blue"), (0.0, "red"), (0.75, "teal")):
        bike(k, x, c)
