from your_package.bl.coded.neocity._parts import facade_block, lobby_door
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tower_bridge", "tower", (29.0, 9.5, 53.4))


def build(k: Kit) -> None:
    facade_block(k, -10, 0, 0, 9, 9, 40, "pearl", "glass", "silver", base_h=3.2, fins=2)
    facade_block(
        k,
        10,
        0,
        0,
        9,
        9,
        48,
        "silver",
        "glass_dk",
        "cyan",
        base_h=3.2,
        step=4.0,
        fins=3,
        glass2="glass",
    )
    lobby_door(k, -4.6, -10, "graphite", "glass_dk")
    lobby_door(k, -4.6, 10, "graphite", "glass")
    k.box(0, 0, 28, 12.0, 4.4, 4.2, "glass", bevel=0.1)
    k.box(0, 0, 28, 12.0, 4.8, 0.5, "steel")
    k.box(0, 0, 32.0, 12.0, 4.8, 0.5, "silver")
    for x in (-3.0, 0.0, 3.0):
        k.box(x, -2.3, 28.5, 0.2, 0.1, 3.5, "silver")
    k.extrude([(-5.5, 28), (-1.0, 28), (-5.5, 22)], "xz", -1.8, -1.4, "steel")
    k.extrude([(5.5, 28), (1.0, 28), (5.5, 22)], "xz", 1.4, 1.8, "steel")
    k.box(-10, 0, 40, 9.6, 9.6, 0.4, "lime")
    k.box(10, 0, 48, 9.6, 9.6, 0.4, "graphite")
    k.cyl(10, 0, 48.4, 0.15, 5.0, "steel", seg=8)
