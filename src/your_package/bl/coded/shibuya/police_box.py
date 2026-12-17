from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import band, openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("police_box", "building", (5.2, 4.7, 3.5))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 5.0, 4.0, 2.9, "plaster", bevel=0.03)
    k.box(0, 0, 0, 5.1, 4.1, 0.35, "steel")
    k.box(0, 0, 2.9, 5.2, 4.2, 0.25, "navy", bevel=0.03)
    k.box(0, 0, 3.15, 3.4, 2.6, 0.12, "navy")
    k.cyl(0, -1.0, 3.27, 0.22, 0.23, "red", seg=8)
    for side, plane, along in (
        ("front", -2.0, 5.0),
        ("left", -2.5, 4.0),
        ("right", 2.5, 4.0),
        ("back", 2.0, 5.0),
    ):
        band(k, side, plane, along, 2.45, 0.3, "blue")
    openings(k, "front", -2.0, [0.0], 0.0, 1.7, 2.2, "steel", "glass_dk")
    openings(k, "front", -2.0, [-1.9, 1.9], 0.9, 0.8, 1.3, "steel", "glass_dk")
    openings(k, "left", -2.5, [-0.8, 0.8], 0.9, 1.0, 1.3, "steel", "glass_dk")
    openings(k, "right", 2.5, [-0.8, 0.8], 0.9, 1.0, 1.3, "steel", "glass_dk")
    openings(k, "back", 2.0, [-1.4, 0.0, 1.4], 0.9, 0.9, 1.3, "steel", "glass_dk")
    k.box(0, -2.0, 2.6, 3.4, 0.7, 0.14, "navy")
    k.box(0, -2.35, 2.45, 3.4, 0.06, 0.3, "pearl")
    for sx in (-1, 1):
        k.box(sx * 1.6, -2.3, 0.0, 0.14, 0.14, 2.6, "steel")
