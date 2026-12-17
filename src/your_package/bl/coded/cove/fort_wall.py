from your_package.bl.coded.cove._masonry import joints
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import band, openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("fort_wall", "structure", (6.0, 1.8, 4.5))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 6.0, 1.8, 0.7, "ochre")
    joints(k, 6.0, 1.8, 0.0, 0.7, 1, 1.5, "rock_dk", "fb")
    k.box(0, 0, 0.7, 6.0, 1.4, 3.0, "stone")
    joints(k, 6.0, 1.4, 0.7, 2.9, 3, 1.5, "rock_dk", "fb")
    for side, plane in (("front", -0.7), ("back", 0.7)):
        for z in (1.65, 2.6):
            band(k, side, plane, 6.0, z, 0.1, "rock_dk")
        openings(k, side, plane, [-1.0, 1.0], 2.0, 0.3, 1.0, "rock_dk", "char")
    for x in (-2.1, 2.1):
        k.box(x, 0, 0.7, 0.8, 1.8, 2.4, "ochre")
        k.box(x, 0, 3.1, 0.9, 1.8, 0.2, "rock_dk")
    for x in (-2.25, -0.75, 0.75, 2.25):
        k.box(x, 0, 3.8, 0.9, 1.6, 0.7, "stone")
    k.box(0, 0, 3.7, 6.0, 1.7, 0.1, "rock_dk")
