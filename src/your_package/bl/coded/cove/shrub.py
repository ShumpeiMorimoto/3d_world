from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("shrub", "plant", (2.21, 1.54, 1.35))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.15, 0.4, "dbrown", seg=6)
    for x, y, z, r, c in (
        (-0.5, 0.1, 0.7, 0.7, "palm_hi"),
        (0.5, -0.1, 0.65, 0.65, "palm"),
        (0.0, 0.3, 0.9, 0.6, "moss"),
        (0.1, -0.4, 0.6, 0.5, "palm_hi"),
    ):
        k.blob(x, y, z, r, r * 0.9, r * 0.75, c)
    for x, y, z in ((-0.9, -0.3, 0.95), (0.8, 0.2, 1.1), (0.0, -0.7, 0.75)):
        k.box(x, y, z, 0.16, 0.16, 0.16, "red")
