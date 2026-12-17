from your_package.bl.coded.neocity._parts import facade_block, lobby_door
from your_package.bl.coded.prim import Kit


def stepped_tower(
    k: Kit, wall: str, glass: str, rib: str, upper: str, accent: str, lawn: str, sign: str
) -> None:
    facade_block(k, 0, 0, 0, 14, 12, 20, wall, glass, rib, base_h=3.4, fins=3)
    lobby_door(k, -6.1, 0, "graphite", "glass_dk", 3.2)
    facade_block(k, 0, 0, 20, 11, 10, 16, wall, glass, rib, step=4.0, fins=2)
    k.box(0, 0, 20, 12.4, 11.4, 0.6, lawn, bevel=0.05)
    facade_block(k, 0, 0, 36, 8, 7, 14, wall, upper, accent, step=3.5)
    k.box(0, 0, 36, 9.4, 8.4, 0.6, lawn, bevel=0.05)
    facade_block(k, 0, 0, 50, 5, 5, 10, rib, glass, wall, step=5.0)
    k.cyl(0, 0, 60, 0.18, 9.5, "steel", seg=8)
    k.box(0, 0, 60, 5.6, 5.6, 0.4, "graphite")
    k.box(0, -3.0, 6.0, 5.0, 0.12, 0.5, sign)
