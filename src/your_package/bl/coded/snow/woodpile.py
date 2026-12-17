from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("woodpile", "prop", (1.5, 1.3, 0.9))


def build(k: Kit) -> None:
    rows = ((0.14, (-0.45, -0.15, 0.15, 0.45)), (0.4, (-0.3, 0.0, 0.3)), (0.66, (-0.15, 0.15)))
    for z, xs in rows:
        for x in xs:
            k.cyl(x, -0.6, z, 0.14, 1.2, "dbrown", seg=6, axis="y")
            k.cyl(x, -0.61, z, 0.115, 0.02, "plank", seg=6, axis="y")
    for sx in (-1, 1):
        k.box(sx * 0.75, 0, 0, 0.1, 0.1, 0.9, "log")
    k.box(0, 0, 0.74, 0.6, 1.3, 0.12, "snow")
    k.box(0, 0, 0.28, 1.5, 1.34, 0.1, "snow", top=(1.1, 1.2))
