from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.snow._cabin import chimney, dress, logs
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("chapel", "tower", (7.4, 12.7, 16.0))


def build(k: Kit) -> None:
    w, d, wh = 6.2, 9.0, 4.6
    k.box(0, 0, 0, w + 0.3, d + 0.3, 0.4, "rock_dk")
    logs(k, w, d, 0.4, wh, wall="stone", seam="rock_dk", pitch=0.5)
    dress(k, w, d, 1.6, 1, 3, 0.0, ww=0.8, wh=2.0)
    for sx in (-1, 1):
        for y in (-3.0, 0.0, 3.0):
            k.box(sx * (w / 2 + 0.3), y + 1.5, 0, 0.6, 0.5, 3.4, "rock_dk")
    snow_roof(k, w, d, 0.4 + wh, 3.0, "red", "y", over=0.5, gable="stone")
    ty = -d / 2 - 1.2
    k.box(0, ty, 0, 3.4, 3.4, 0.4, "rock_dk")
    logs(k, 3.2, 3.2, 0.4, 8.0, 0.0, ty, wall="stone", seam="rock_dk", pitch=0.5)
    openings(k, "front", ty - 1.6, [0.0], 0.4, 1.6, 2.6, "log", "dbrown")
    openings(k, "front", ty - 1.6, [0.0], 4.6, 0.6, 1.6, "log", "yellow")
    for sx in (-1, 1):
        openings(k, "left" if sx < 0 else "right", sx * 1.6, [ty], 4.6, 0.6, 1.6, "log", "yellow")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 1.45, ty + sy * 1.45, 8.4, 0.3, 0.3, 1.8, "log")
    k.cyl(0, ty, 8.4, 0.35, 0.8, "yellow", seg=6, r2=0.2)
    k.box(0, ty, 10.2, 3.6, 3.6, 0.25, "log")
    k.cyl(0, ty, 10.45, 2.3, 4.6, "red", seg=6, r2=0.1)
    k.cyl(0, ty, 12.6, 1.2, 2.4, "snow", seg=6, r2=0.12)
    k.cyl(0, ty, 15.0, 0.1, 1.0, "yellow", seg=6)
    k.box(0, ty, 14.6, 0.7, 0.14, 0.12, "yellow")
    chimney(k, 2.0, 2.0, 5.0, 8.4, 0.6)
