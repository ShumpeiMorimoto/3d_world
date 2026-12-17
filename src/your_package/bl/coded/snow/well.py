from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("well", "structure", (3.0, 2.7, 3.7))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.95, 0.9, "stone", seg=10)
    k.cyl(0, 0, 0.9, 1.0, 0.12, "rock_dk", seg=10)
    k.cyl(0, 0, 0.95, 0.68, 0.1, "log", seg=10)
    for i in range(5):
        k.box(
            0.95 * 0.9 * (1 if i % 2 else -1) * 0 + (i - 2) * 0.0,
            -0.96,
            0.15 + (i % 2) * 0.3,
            0.5,
            0.05,
            0.26,
            "rock_dk",
        )
    for sx in (-1, 1):
        k.box(sx * 1.0, 0, 0.9, 0.16, 0.16, 1.7, "log")
    k.cyl(-1.0, 0, 1.9, 0.1, 2.0, "log", seg=6, axis="x")
    k.box(0, 0.05, 1.2, 0.04, 0.04, 0.7, "log")
    k.box(0, 0.05, 0.95, 0.3, 0.3, 0.3, "log")
    snow_roof(k, 1.8, 2.4, 2.6, 0.7, "red", "x", over=0.3, icicles=3, gable="log")
    k.box(0.5, -1.2, 0, 1.2, 0.5, 0.25, "snow")
