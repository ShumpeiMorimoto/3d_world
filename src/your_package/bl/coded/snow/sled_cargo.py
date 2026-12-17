from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("sled_cargo", "vehicle", (1.2, 3.0, 1.2))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.extrude(
            [
                (-1.5, 0.45),
                (-1.35, 0.15),
                (-1.15, 0.0),
                (1.4, 0.0),
                (1.4, 0.1),
                (-1.1, 0.1),
                (-1.3, 0.2),
                (-1.38, 0.5),
            ],
            "yz",
            sx * 0.45 - 0.05,
            sx * 0.45 + 0.05,
            "log",
        )
        for y in (-0.8, 0.0, 0.8):
            k.box(sx * 0.45, y, 0.1, 0.1, 0.1, 0.25, "log")
    k.box(0, 0, 0.35, 1.1, 2.6, 0.1, "plank")
    for y in (-1.0, -0.3, 0.4, 1.1):
        k.box(0, y, 0.33, 1.2, 0.1, 0.06, "log")
    k.box(0.0, 0.4, 0.45, 0.8, 0.8, 0.6, "dbrown", rz=0.2)
    k.box(-0.1, -0.5, 0.45, 0.6, 0.6, 0.4, "plank", rz=-0.3)
    k.box(0, 0.4, 0.45, 1.0, 1.4, 0.0 + 0.05, "red", top=(0.9, 1.3))
    k.box(0.0, 0.4, 1.05, 0.7, 0.7, 0.1, "snow", rz=0.2)
    k.box(0, -1.2, 0.45, 1.0, 0.3, 0.07, "snow")
