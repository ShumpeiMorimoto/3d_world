from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("sign_gate", "structure", (6.4, 1.6, 5.0))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 2.7, 0, 0, 0.45, 0.45, 3.8, "log")
        k.box(sx * 2.7, 0, 0, 0.7, 0.7, 0.5, "dbrown")
        k.box(sx * 2.0, 0, 2.6, 0.12, 0.12, 1.2, "log", rz=0)
    k.box(0, 0, 3.6, 6.0, 0.4, 0.4, "log")
    k.box(0, 0, 2.7, 3.2, 0.14, 0.9, "red")
    for i in range(5):
        k.box(-1.2 + i * 0.6, -0.09, 2.9, 0.34, 0.05, 0.4, "yellow")
    for sx in (-1.2, 1.2):
        k.box(sx, 0, 3.4, 0.07, 0.07, 0.3, "dbrown")
    snow_roof(k, 1.3, 6.2, 4.0, 0.6, "dbrown", "x", over=0.1, pad=0.14, icicles=4)
    k.box(-2.2, -0.6, 0, 1.2, 0.5, 0.3, "snow")
