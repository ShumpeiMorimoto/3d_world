from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.snow._cabin import FOUND, chimney, dress, drifts, logs
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("workshop", "building", (6.1, 6.6, 5.8))


def build(k: Kit) -> None:
    w, d, wh = 5.2, 4.2, 2.6
    k.box(0, 0, 0, w + 0.24, d + 0.24, FOUND, "stone")
    logs(k, w, d, FOUND, wh)
    dress(k, w, d, FOUND + 1.0, 1, 1, -1.0)
    openings(k, "front", -d / 2, [-1.0], FOUND, 2.2, 1.9, "log", "orange")
    openings(k, "front", -d / 2, [1.4], FOUND, 0.9, 1.9, "log", "slate")
    snow_roof(k, w, d, FOUND + wh, 1.5, "slate", "y", over=0.4)
    chimney(k, 0.0, d / 2 + 0.5, 0, FOUND + wh + 2.6, 1.0)
    k.box(-1.0, -d / 2 - 0.9, 0, 0.7, 0.4, 0.55, "slate")
    k.box(-1.0, -d / 2 - 0.9, 0.55, 1.0, 0.3, 0.2, "slate")
    k.box(2.6, -d / 2 - 0.9, 0, 0.9, 0.9, 0.5, "log")
    drifts(k, w, d)
