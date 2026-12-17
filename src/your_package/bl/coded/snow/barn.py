from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.snow._cabin import FOUND, drifts
from your_package.bl.coded.snow._roof import snow_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("barn", "building", (10.0, 9.0, 8.0))


def build(k: Kit) -> None:
    w, d, wh = 8.8, 7.4, 3.6
    k.box(0, 0, 0, w + 0.24, d + 0.24, FOUND, "stone")
    k.box(0, 0, FOUND, w, d, wh, "plank")
    for sy in (-1, 1):
        for i in range(11):
            k.box(
                -w / 2 + 0.4 + i * (w - 0.8) / 10, sy * (d / 2 + 0.02), FOUND, 0.14, 0.08, wh, "log"
            )
    for sx in (-1, 1):
        for i in range(9):
            k.box(
                sx * (w / 2 + 0.02), -d / 2 + 0.4 + i * (d - 0.8) / 8, FOUND, 0.08, 0.14, wh, "log"
            )
    for z in (FOUND + 1.2, FOUND + 2.4):
        k.box(0, 0, z, w + 0.08, d + 0.08, 0.1, "log")
    openings(k, "front", -d / 2, [0.0], FOUND, 3.2, 3.0, "log", "dbrown")
    for s in (-1, 1):
        k.extrude(
            [(s * 1.6, 0.5), (s * 1.3, 0.5), (-s * 1.6, 3.4), (-s * 1.3, 3.4)],
            "xz",
            -d / 2 - 0.11,
            -d / 2 - 0.05,
            "plank",
        )
    openings(k, "front", -d / 2, [-3.2, 3.2], FOUND + 1.4, 0.8, 0.9, "log", "yellow")
    openings(k, "back", d / 2, [-2.0, 2.0], FOUND + 1.4, 0.8, 0.9, "log", "yellow")
    openings(k, "left", -w / 2, [-1.6, 1.6], FOUND + 1.4, 0.8, 0.9, "log", "yellow")
    openings(k, "right", w / 2, [-1.6, 1.6], FOUND + 1.4, 0.8, 0.9, "log", "yellow")
    snow_roof(k, w, d, FOUND + wh, 3.0, "crimson", "y", over=0.5, gable="plank")
    k.box(0, -d / 2 - 0.4, FOUND + wh + 1.9, 0.14, 0.9, 0.14, "log")
    drifts(k, w, d)
