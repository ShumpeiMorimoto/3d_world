from your_package.bl.coded.cove._ship import sail
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("raft", "ship", (2.6, 3.6, 3.6))


def build(k: Kit) -> None:
    for i in range(6):
        k.cyl(
            -1.1 + 0.44 * i,
            -1.8,
            0.205,
            0.22,
            3.6,
            "driftwood" if i % 2 else "plank",
            seg=8,
            axis="y",
        )
    for y in (-1.2, 0.0, 1.2):
        k.box(0, y, 0.38, 2.6, 0.18, 0.12, "dbrown")
        k.box(0, y, 0.5, 2.5, 0.08, 0.05, "rope")
    k.cyl(0, -0.3, 0.44, 0.09, 3.0, "dbrown", seg=6)
    sail(k, 0, -0.6, 1.2, 1.7, 1.7, 0.3, "sail")
    k.box(0.4, -0.3, 3.2, 0.8, 0.05, 0.4, "red")
    k.box(0.8, 0.9, 0.5, 0.5, 0.5, 0.45, "plank")
