from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.snow._cabin import logs
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("bell_tower", "tower", (5.2, 5.2, 12.0))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 4.0, 4.0, 0.5, "rock_dk")
    logs(k, 3.6, 3.6, 0.5, 4.6, wall="stone", seam="rock_dk", pitch=0.5)
    openings(k, "front", -1.8, [0.0], 0.5, 1.2, 2.2, "log", "dbrown")
    for s in (-1, 1):
        openings(k, "left" if s < 0 else "right", s * 1.8, [0.0], 2.4, 0.3, 1.2, "log", "dbrown")
    openings(k, "back", 1.8, [0.0], 2.4, 0.3, 1.2, "log", "dbrown")
    z = 5.1
    k.box(0, 0, z, 4.0, 4.0, 0.25, "log")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 1.75, sy * 1.75, z + 0.25, 0.3, 0.3, 3.0, "log")
    for s in (-1, 1):
        k.box(0, s * 1.75, z + 0.3, 3.2, 0.12, 0.8, "log")
        k.box(s * 1.75, 0, z + 0.3, 0.12, 3.2, 0.8, "log")
        k.box(0, s * 1.75, z + 3.0, 3.6, 0.2, 0.3, "log")
        k.box(s * 1.75, 0, z + 3.0, 0.2, 3.6, 0.3, "log")
    k.cyl(0, 0, z + 1.4, 0.55, 1.1, "yellow", seg=8, r2=0.3)
    k.box(0, 0, z + 2.5, 0.16, 0.16, 0.6, "log")
    snow_roof(k, 4.0, 4.0, z + 3.3, 2.6, "red", "y", over=0.6)
    k.box(0, 0, z + 3.3 + 2.6, 0.1, 0.1, 0.9, "yellow")
