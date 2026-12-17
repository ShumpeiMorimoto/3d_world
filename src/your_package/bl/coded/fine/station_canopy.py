from your_package.bl.coded.fine._color_panel import Frame, panel
from your_package.bl.coded.fine._street_parts import rail, strut
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("station_canopy", "structure", (24.0, 8.0, 6.3), grade="fine")

COL = [(0.0, 0.0), (0.4, 0.0), (0.4, 0.14), (0.21, 0.22), (0.18, 4.45), (0.0, 4.5)]


def build(k: Kit) -> None:
    for y in (-3.4, 3.7):
        k.box(0, y, 0, 24.0, 0.8, 0.1, "graphite")
    for i in range(6):
        x = -10.0 + 4.0 * i
        k.lathe(COL, "steel", seg=6, at=(x, -3.4, 0.1))
        k.box(x, 3.7, 0.1, 0.4, 0.4, 5.6, "steel")
        k.box(x + 1.4, -3.2, 3.9, 1.2, 0.08, 0.7, ("pearl", "yellow", "navy")[i % 3])
    for i in range(6):
        x0 = -12.0 + 4.0 * i + 2.0
        k.extrude(
            [(-4.0, 5.35), (4.0, 6.05), (4.0, 6.2), (-4.0, 5.5)], "yz", x0 - 1.9, x0 + 1.9, "glass"
        )
    for i in range(7):
        x = -12.0 + 4.0 * i
        k.extrude(
            [(-4.0, 5.3), (4.0, 6.0), (4.0, 6.3), (-4.0, 5.6)], "yz", x - 0.1, x + 0.1, "steel"
        )
    k.box(0, -3.9, 4.95, 24.0, 0.3, 0.85, "navy")
    panel(
        k,
        Frame(),
        -4.05,
        -1,
        23.4,
        5.0,
        0.75,
        5,
        ("navy", "pearl", "yellow", "glass"),
        ("yellow", "pearl"),
        n=8,
        gap=0.05,
    )
    for i in range(6):
        x = -10.0 + 4.0 * i
        strut(k, "yz", x - 0.05, x + 0.05, (-3.4, 4.0), (-2.0, 5.3), 0.12, "steel")
    k.box(0, 3.85, 4.95, 24.0, 0.3, 0.85, "steel")
    rail(k, [(-12.0, -4.03, 5.28), (12.0, -4.03, 5.28)], 0.07, "steel")
    rail(k, [(-12.0, 4.05, 5.9), (12.0, 4.05, 5.9)], 0.07, "steel")
    for x in (-10.0, 2.0):
        rail(k, [(x + 0.3, 4.05, 5.9), (x + 0.3, 4.05, 0.1)], 0.05, "steel")
