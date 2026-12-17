from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cargo_pile", "prop", (2.6, 1.6, 1.9))


def build(k: Kit) -> None:
    for x, y, z, c in (
        (-0.6, 0.0, 0, "plank"),
        (0.5, 0.0, 0, "driftwood"),
        (-0.1, 0.0, 0.9, "plank"),
    ):
        k.box(x, y, z, 0.9, 0.9, 0.9, c)
        k.box(x, y, z + 0.9, 0.96, 0.96, 0.04, "dbrown")
        k.box(x, y - 0.46, z + 0.1, 0.7, 0.04, 0.12, "dbrown")
        k.box(x, y - 0.46, z + 0.62, 0.7, 0.04, 0.12, "dbrown")
    k.cyl(0.85, -0.7, 0, 0.4, 0.8, "dbrown", seg=8, r2=0.45)
    k.cyl(0.85, -0.7, 0.8, 0.45, 0.05, "char", seg=8)
    k.blob(-0.9, -0.7, 0.3, 0.45, 0.35, 0.3, "rope")
    k.blob(-0.2, -0.8, 0.25, 0.4, 0.3, 0.25, "rope")
    k.box(-0.1, 0, 1.8, 0.7, 0.08, 0.1, "red")
