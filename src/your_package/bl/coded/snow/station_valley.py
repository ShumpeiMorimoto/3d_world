from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.snow._cabin import dress, drifts, logs
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("station_valley", "building", (11.6, 11.9, 7.6))


def build(k: Kit) -> None:
    w, d, wh = 10.0, 8.0, 4.4
    k.box(0, 0, 0, w + 0.3, d + 0.3, 0.8, "stone")
    logs(k, w, d, 0.8, wh, pitch=0.5)
    k.box(0, -d / 2 - 1.6, 0, w + 0.3, 3.0, 0.3, "stone")
    for plane, side in ((-d / 2, "front"), (d / 2, "back")):
        openings(k, side, plane, [0.0], 0.8, 5.0, 3.7, "log", "char")
    dress(k, w, d, 2.0, 3, 2, 0.0, ww=1.0, wh=1.0)
    for x in (-1.2, 1.2):
        for y in (-d / 2 + 0.9, d / 2 - 0.9):
            k.cyl(x - 0.2, y, 3.1, 1.3, 0.4, "steel", seg=12, axis="x")
            k.box(x, y, 0.8, 0.4, 0.4, 2.3, "steel")
    snow_roof(k, d, w, 0.8 + wh, 2.0, "red", "x", over=0.8, icicles=0)
    for sx in (-1, 1):
        k.box(sx * 4.0, -d / 2 - 2.4, 0.3, 0.2, 0.2, 2.8, "log")
    k.box(0, -d / 2 - 2.4, 3.1, w, 0.2, 0.2, "log")
    drifts(k, w, d)
