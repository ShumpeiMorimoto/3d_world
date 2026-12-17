from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("woodshed", "structure", (5.2, 3.4, 3.4))


def build(k: Kit) -> None:
    k.box(0, 0.9, 0, 4.4, 0.4, 2.2, "dbrown")
    for i in range(8):
        k.box(0, 0.9, 0.25 + i * 0.27, 4.5, 0.46, 0.06, "log")
    for sx in (-1, 1):
        k.box(sx * 2.1, -1.0, 0, 0.2, 0.2, 2.3, "log")
        k.box(sx * 2.1, 0.9, 0, 0.2, 0.2, 2.3, "log")
        k.box(sx * 2.0, 0.1, 0, 0.3, 1.6, 2.2, "dbrown")
    k.box(0, -0.1, 0, 3.6, 1.2, 0.2, "plank")
    for row in range(4):
        for i in range(3):
            k.box(-1.2 + i * 1.2, 0.1 + 0.0, 0.2 + row * 0.5, 1.1, 0.9, 0.46, "plank")
            k.box(-1.2 + i * 1.2, -0.38, 0.2 + row * 0.5 + 0.2, 1.0, 0.06, 0.08, "log")
    snow_roof(k, 3.0, 4.4, 2.2, 0.9, "red", "x", over=0.4, icicles=3)
