from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("station_canopy", "structure", (24.0, 8.0, 6.3))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 24.0, 8.0, 0.1, "graphite")
    for i in range(6):
        x = -10.0 + 4.0 * i
        k.box(x, -3.4, 0.1, 0.7, 0.7, 0.3, "graphite")
        k.box(x, -3.4, 0.4, 0.45, 0.45, 4.6, "steel")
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
    paint(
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
        n=12,
        gap=0.05,
    )
    k.box(0, 3.85, 4.95, 24.0, 0.3, 0.85, "steel")
