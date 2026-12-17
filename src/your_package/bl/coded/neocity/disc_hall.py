from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("disc_hall", "building", (26.0, 26.0, 17.0), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 6.0, 4.2, "silver", seg=16)
    k.cyl(0, 0, 1.0, 6.12, 1.8, "glass", seg=16)
    k.cyl(0, 0, 4.2, 3.0, 4.0, "steel", seg=12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 9.0, sy * 9.0, 0, 1.4, 1.4, 8.6, "graphite", bevel=0.05)
    k.cyl(0, 0, 8.0, 10.0, 1.2, "graphite", seg=16, r2=13.0)
    k.cyl(0, 0, 9.2, 13.0, 0.4, "cyan", seg=16)
    k.cyl(0, 0, 9.6, 13.0, 2.4, "glass", seg=16, r2=12.6)
    k.cyl(0, 0, 12.0, 13.0, 0.5, "pearl", seg=16)
    k.cyl(0, 0, 12.5, 12.5, 2.4, "pearl", seg=16, r2=6.0)
    k.cyl(0, 0, 14.9, 6.0, 1.3, "glass", seg=16, r2=3.5)
    k.cyl(0, 0, 16.2, 0.2, 0.8, "magenta", seg=8)
    openings(k, "front", -6.0, [0.0], 0.0, 2.4, 2.6, "graphite", "glass_dk")
    k.box(0, -6.2, 4.0, 4.0, 1.2, 0.2, "cyan")
