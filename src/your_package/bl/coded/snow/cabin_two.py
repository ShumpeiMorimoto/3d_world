from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.snow._cabin import FOUND, chimney, door, dress, drifts, logs
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("cabin_two", "building", (7.2, 6.7, 7.6))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 5.6, 4.8, FOUND, "stone")
    logs(k, 5.4, 4.6, FOUND, 2.4)
    dress(k, 5.4, 4.6, FOUND + 0.95, 3, 2, 0.0)
    door(k, 0.0, -2.3)
    z1 = FOUND + 2.4
    logs(k, 5.8, 5.0, z1, 2.2)
    dress(k, 5.8, 5.0, z1 + 0.7, 3, 2)
    k.box(0, -3.0, z1 - 0.06, 3.2, 0.9, 0.12, "log")
    k.box(0, -3.4, z1 + 0.05, 3.2, 0.08, 0.1, "log")
    k.box(0, -3.4, z1 + 0.8, 3.3, 0.1, 0.1, "log")
    for sx in (-1, 0, 1):
        k.box(sx * 1.55, -3.4, z1, 0.1, 0.1, 0.9, "log")
    openings(k, "front", -2.5, [0.0], z1 + 0.1, 0.9, 1.6, "log", "red")
    for sx in (-1, 1):
        k.box(sx * 1.55, -3.4, 0, 0.18, 0.18, z1, "log")
    snow_roof(k, 5.0, 5.8, z1 + 2.2, 1.9, "teal", "x", over=0.7)
    chimney(k, 2.2, 0.0, z1 + 1.5, z1 + 4.6)
    drifts(k, 5.4, 4.6)
