from your_package.bl.coded.neocity._parts import facade_block, lobby_door
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import band
from your_package.bl.coded.spec import Spec

SPEC = Spec("tower_cantilever", "tower", (22.4, 12.5, 52.0))


def build(k: Kit) -> None:
    facade_block(k, 0, 0, 0, 16, 12, 18, "pearl", "glass", "silver", base_h=3.4, fins=3)
    lobby_door(k, -6.1, 0, "graphite", "glass_dk", 3.2)
    k.box(0, 0, 18, 16, 12, 12, "graphite", bevel=0.05)
    k.box(0, -4.2, 18.2, 9.0, 3.0, 11.6, "glass_dk")
    for x in (-7.2, -2.4, 2.4, 7.2):
        k.box(x, -5.6, 18, 1.2, 1.2, 12, "steel", bevel=0.05)
    k.box(0, 0, 18, 16.4, 12.4, 0.5, "cyan")
    facade_block(k, 3, 0, 30, 22, 12, 22, "silver", "glass", "pearl", step=4.4, fins=4)
    k.box(3, 0, 30, 22.4, 12.4, 0.6, "cyan")
    k.box(3, 0, 52 - 0.6, 22.4, 12.4, 0.6, "lime", bevel=0.05)
    k.extrude([(8.0, 30), (14.0, 30), (8.0, 14), (7.4, 14)], "xz", -0.5, 0.5, "steel")
    band(k, "right", 14.0, 11.4, 30.4, 2.0, "cyan")
