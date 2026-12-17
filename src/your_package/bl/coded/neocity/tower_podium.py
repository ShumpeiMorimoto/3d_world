from your_package.bl.coded.neocity._parts import base_bays, facade_block, lobby_door, ribbons
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tower_podium", "tower", (29.0, 21.0, 51.0))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 28, 20, 4.6, "steel", bevel=0.05)
    k.box(0, 0, 4.6, 28, 20, 5.6, "pearl", bevel=0.05)
    base_bays(k, 0, 0, 28, 20, 4.6, 0.0, "glass_dk", doors=(-6.0, 6.0))
    ribbons(k, 28, 20, 5.4, 3.6, "glass", inset=1.5)
    for x in (-10, -5, 0, 5, 10):
        k.box(x, -10.1, 4.6, 0.3, 0.2, 5.6, "silver")
    lobby_door(k, -10.0, -6, "graphite", "glass_dk", 3.4)
    lobby_door(k, -10.0, 6, "graphite", "glass_dk", 3.4)
    k.box(0, -11.0, 3.6, 12.0, 2.0, 0.3, "cyan")
    k.box(0, 0, 10.2, 28.4, 20.4, 0.5, "silver")
    k.box(-8, 2, 10.7, 10, 10, 0.5, "lime", bevel=0.05)
    k.box(8, 6, 10.7, 8, 6, 0.5, "lime", bevel=0.05)
    facade_block(k, 0, 3, 10.7, 10, 9, 36, "pearl", "glass", "silver", step=4.0, fins=2)
    k.box(0, 3, 10.7, 10.4, 9.4, 0.5, "cyan")
    k.box(0, 3, 46.7, 10.8, 9.8, 0.4, "graphite")
    k.cyl(0, 3, 47.1, 0.18, 3.8, "steel", seg=8)
    ribbons(k, 10, 9, 20, 1.2, "cyan", inset=0.3)
