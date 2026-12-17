from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._cabin import FOUND, chimney, door, dress, drifts, logs
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("inn", "building", (11.6, 9.9, 9.2))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 10.2, 7.2, FOUND, "stone")
    logs(k, 10.0, 7.0, FOUND, 2.8, wall="stone", seam="rock_dk", pitch=0.5)
    dress(k, 10.0, 7.0, FOUND + 1.0, 4, 3, -3.0, ww=0.9, wh=1.0)
    door(k, -3.0, -3.5, w=1.2, h=2.1)
    z1 = FOUND + 2.8
    logs(k, 10.4, 7.4, z1, 2.4)
    dress(k, 10.4, 7.4, z1 + 0.8, 4, 3, ww=0.9, wh=1.0)
    k.box(-3.0, -4.6, z1 - 0.15, 3.6, 1.8, 0.15, "log")
    k.box(-3.0, -4.6, z1, 3.8, 1.9, 0.14, "snow")
    for sx in (-1, 1):
        k.box(-3.0 + sx * 1.6, -5.3, 0, 0.22, 0.22, z1 - 0.15, "log")
    snow_roof(k, 7.4, 10.4, z1 + 2.4, 2.6, "red", "x", over=0.6)
    chimney(k, -3.4, 0.0, z1 + 1.2, z1 + 2.4 + 3.4, 0.9)
    chimney(k, 3.4, 1.0, z1 + 1.2, z1 + 2.4 + 3.4, 0.9)
    k.box(2.5, -3.9, z1 + 0.9, 0.12, 0.9, 0.12, "log")
    k.box(2.5, -4.35, z1 + 0.25, 0.08, 0.9, 0.7, "red")
    drifts(k, 10.0, 7.0)
