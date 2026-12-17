from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pier_stairs", "structure", (3.0, 4.0, 3.6))


def build(k: Kit) -> None:
    for i in range(8):
        k.box(0, -1.75 + 0.5 * i, 0, 2.6, 0.5, 0.3 * (i + 1), "plank" if i % 2 else "driftwood")
    for s in (-1, 1):
        k.extrude(
            [(-2.0, 0.0), (2.0, 0.0), (2.0, 2.4)], "yz", s * 1.35 - 0.1, s * 1.35 + 0.1, "dbrown"
        )
        k.extrude(
            [(-1.9, 1.3), (1.9, 3.4), (1.9, 3.55), (-1.9, 1.45)],
            "yz",
            s * 1.35 - 0.05,
            s * 1.35 + 0.05,
            "rope",
        )
        k.cyl(s * 1.35, -1.9, 0, 0.1, 1.45, "dbrown", seg=6)
        k.cyl(s * 1.35, 1.9, 2.2, 0.1, 1.4, "dbrown", seg=6)
