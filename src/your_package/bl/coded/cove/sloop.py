from your_package.bl.coded.cove._ship import bulwark, layer, mast, ports
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("sloop", "ship", (4.0, 17.0, 13.5))
ST = [(-6.5, 0.15), (-5.5, 0.9), (-3.0, 1.6), (0.0, 1.9), (3.0, 1.8), (5.5, 1.6), (6.5, 1.4)]


def build(k: Kit) -> None:
    layer(k, ST, 0.5, 0.0, 0.6, "dbrown")
    layer(k, ST, 0.85, 0.6, 1.4, "driftwood")
    layer(k, ST, 1.0, 1.4, 2.3, "plank")
    layer(k, ST, 1.04, 2.3, 2.5, "red")
    layer(k, ST, 0.93, 2.5, 2.65, "plank")
    bulwark(k, ST, 2.65, 3.2, "dbrown")
    ports(k, ST, [-2.0, 0.0, 2.0], 1.7, 0.5, 0.4, "char")
    k.box(0, 4.3, 2.65, 2.8, 2.2, 1.3, "plank")
    k.box(0, 4.3, 3.95, 3.2, 2.6, 0.15, "dbrown")
    k.box(0, 5.42, 2.9, 0.8, 0.08, 0.5, "yellow")
    mast(k, -0.8, 2.65, 10.6, 0.22)
    k.cyl(0, -0.4, 4.0, 0.08, 6.4, "dbrown", seg=6, axis="y")
    k.extrude([(-0.5, 4.2), (-0.5, 12.0), (5.6, 4.3)], "yz", -0.05, 0.05, "sail")
    k.cyl(0, -9.2, 3.4, 0.14, 3.0, "dbrown", seg=6, axis="y")
    k.extrude([(-9.0, 3.5), (-1.1, 12.2), (-1.1, 4.0)], "yz", -0.05, 0.05, "sail")
    k.box(0.6, -0.8, 12.9, 1.2, 0.05, 0.6, "red")
    k.box(0, 6.6, 0.2, 0.3, 0.6, 2.4, "dbrown")
