from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("signpost", "prop", (1.65, 0.91, 2.4))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.1, 2.3, "dbrown", seg=6)
    k.box(0, 0, 0, 0.5, 0.5, 0.2, "stone")
    arrow = [(0.0, -0.15), (0.65, -0.15), (0.9, 0.0), (0.65, 0.15), (0.0, 0.15)]
    for z, rz, c in ((1.9, 0.2, "plank"), (1.55, -0.5, "driftwood"), (1.2, 2.6, "plank")):
        k.extrude(arrow, "xy", z, z + 0.26, c, rz=rz)
        k.extrude(
            [(0.15, -0.05), (0.55, -0.05), (0.55, 0.05), (0.15, 0.05)],
            "xy",
            z + 0.26,
            z + 0.3,
            "red",
            rz=rz,
        )
    k.cyl(0, 0, 2.3, 0.14, 0.1, "yellow", seg=6)
