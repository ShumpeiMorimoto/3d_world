from your_package.bl.coded.cove._ship import bulwark, layer, mast, ports, sail, yard
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("galleon", "ship", (9.0, 27.2, 23.4))
ST = [
    (-11.0, 0.2),
    (-9.5, 1.3),
    (-7.0, 2.5),
    (-3.0, 3.2),
    (2.0, 3.4),
    (6.0, 3.2),
    (9.0, 2.9),
    (11.0, 2.5),
]


def build(k: Kit) -> None:
    layer(k, ST, 0.45, 0.0, 0.9, "dbrown")
    layer(k, ST, 0.8, 0.9, 2.0, "driftwood")
    layer(k, ST, 1.0, 2.0, 3.4, "plank")
    layer(k, ST, 1.04, 3.4, 3.7, "yellow")
    layer(k, ST, 1.0, 3.7, 4.4, "dbrown")
    layer(k, ST, 0.93, 4.4, 4.55, "plank")
    bulwark(k, ST, 4.55, 5.3, "dbrown")
    ports(k, ST, [-6.0, -3.5, -1.0, 1.5, 4.0], 2.4, 0.7, 0.5, "char")
    ports(k, ST, [-4.7, -2.2, 0.3, 2.8], 3.8, 0.6, 0.45, "char")
    k.box(0, 8.5, 4.55, 5.4, 5.0, 1.8, "plank")
    k.box(0, 8.5, 6.35, 5.8, 5.4, 0.2, "dbrown")
    for x in (-1.6, 0.0, 1.6):
        k.box(x, 11.02, 4.9, 0.9, 0.1, 0.8, "yellow")
    k.box(0, 5.9, 4.55, 5.4, 0.12, 1.8, "dbrown")
    for y, h, w in ((-6.5, 14.0, 7.0), (-1.5, 17.5, 8.4), (5.0, 11.5, 6.4)):
        mast(k, y, 4.55, h, 0.3)
        yard(k, y, 4.9 + h * 0.62, w + 0.6)
        yard(k, y, 4.55 + h * 0.97 - 1.0, w * 0.7 + 0.6)
        sail(k, 0, y - 0.35, 5.0, w, h * 0.55, 0.9, "sail")
        sail(k, 0, y - 0.35, 5.3 + h * 0.62, w * 0.7, h * 0.3, 0.7, "sail")
    k.box(0.9, -1.5, 22.0, 1.6, 0.06, 0.8, "red")
    k.cyl(0, -1.5, 22.0, 0.07, 1.4, "dbrown", seg=6)
    k.cyl(0, -15.5, 5.0, 0.18, 4.6, "dbrown", seg=8, axis="y")
    k.extrude([(-15.2, 5.1), (-7.0, 15.0), (-7.0, 5.6)], "yz", -0.05, 0.05, "sail")
    k.box(0, -11.2, 2.6, 0.5, 0.8, 1.2, "yellow")
    k.box(0, 11.3, 0.3, 0.3, 0.7, 3.4, "dbrown")
    k.cyl(0, -3.8, 4.55, 0.5, 0.7, "dbrown", seg=8)
