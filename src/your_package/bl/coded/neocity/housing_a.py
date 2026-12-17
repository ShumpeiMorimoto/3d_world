from your_package.bl.coded.neocity._parts import ribbons
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("housing_a", "building", (15.0, 10.0, 14.0))


def build(k: Kit) -> None:
    k.box(-1, 0, 0, 12, 9, 4.2, "silver", bevel=0.05)
    k.box(1.5, -0.4, 4.2, 12, 9.4, 4.2, "pearl", bevel=0.05)
    k.box(-1.5, 0, 8.4, 10, 9, 4.2, "silver", bevel=0.05)
    ribbons(k, 12, 9, 1.4, 1.8, "glass")
    k.box(1.5, -5.18, 5.4, 8, 0.1, 1.8, "glass")
    k.box(1.5, 4.5, 5.4, 8, 0.1, 1.8, "glass")
    for x in (-2.5, -0.5, 1.5, 3.5, 5.5):
        k.box(x, -5.23, 5.4, 0.14, 0.1, 1.8, "pearl")
        k.box(x, 4.55, 5.4, 0.14, 0.1, 1.8, "pearl")
    k.box(-4.55, -0.4, 5.4, 0.1, 7.4, 1.8, "glass")
    k.box(7.55, -0.4, 5.4, 0.1, 7.4, 1.8, "glass")
    ribbons(k, 10, 9, 9.6, 1.8, "glass_dk")
    for x in (-3.5, 0.5):
        k.box(x, -5.0, 0.0, 2.0, 0.3, 0.4, "graphite")
    openings(k, "front", -4.5, [-4.0, 1.0], 0.0, 1.9, 2.3, "orange", "glass_dk")
    openings(k, "front", -4.5, [3.6], 0.9, 2.2, 1.8, "graphite", "glass_dk")
    for x in (-1.5, 3.6):
        k.box(x, -4.8, 0.0, 2.4, 0.5, 0.5, "graphite", bevel=0.04)
        k.blob(x, -4.8, 0.7, 0.5, 0.25, 0.3, "lime")
    k.box(7.5, -5.2, 4.2, 4.0, 1.4, 0.3, "graphite")
    k.box(7.5, -5.85, 4.5, 4.0, 0.08, 1.0, "orange")
    k.box(-5.0, -4.6, 8.4, 3.0, 1.6, 0.3, "graphite")
    k.box(-5.0, -5.3, 8.7, 3.0, 0.08, 1.0, "cyan")
    k.box(-1.5, 0, 12.6, 10.2, 9.2, 0.4, "graphite")
    k.box(-1.5, 0, 13.0, 8, 6, 0.5, "lime")
    k.blob(0.5, 1.0, 13.9, 0.9, 0.9, 0.7, "lime")
    k.box(5.0, 4.5, 8.4, 1.4, 1.2, 0.8, "graphite")
