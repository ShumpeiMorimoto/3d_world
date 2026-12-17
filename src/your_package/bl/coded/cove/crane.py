from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("crane", "structure", (4.6, 8.2, 8.7))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 4.6, 4.6, 0.6, "stone")
    k.box(0, 0, 0.6, 4.0, 4.0, 0.15, "plank")
    k.cyl(0, 0, 0.6, 0.32, 7.0, "dbrown", seg=8)
    for s in (-1, 1):
        k.extrude(
            [(-1.8, 0.6), (-1.5, 0.6), (0.0, 5.0), (-0.3, 5.0)],
            "yz",
            s * 0.9 - 0.12,
            s * 0.9 + 0.12,
            "driftwood",
        )
    k.extrude([(0.0, 7.0), (-5.5, 8.3), (-5.5, 8.7), (0.0, 7.5)], "yz", -0.17, 0.17, "dbrown")
    k.extrude([(0.0, 5.5), (-4.6, 8.2), (-4.6, 8.4), (0.0, 5.8)], "yz", -0.1, 0.1, "driftwood")
    k.box(0, 1.6, 7.2, 1.0, 1.4, 1.0, "rock_dk")
    k.extrude([(0.0, 7.4), (1.6, 7.6), (1.6, 7.4)], "yz", -0.08, 0.08, "driftwood")
    k.cyl(0, -5.3, 5.6, 0.05, 2.9, "rope", seg=6)
    k.box(0, -5.3, 5.2, 0.35, 0.35, 0.45, "rock_dk")
    k.box(0, -5.3, 4.0, 1.1, 1.1, 1.1, "plank")
    k.box(0, -5.3, 4.5, 1.14, 1.14, 0.1, "dbrown")
    k.cyl(0, 1.3, 1.2, 0.5, 0.5, "dbrown", seg=8, axis="x")
    k.box(0, 1.3, 1.1, 0.8, 0.5, 0.2, "rock_dk")
