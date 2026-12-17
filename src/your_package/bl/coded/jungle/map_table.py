from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("map_table", "prop", (1.5, 1.0, 0.95))


def build(k: Kit) -> None:
    k.box(0, 0, 0.8, 1.5, 1.0, 0.07, "plank")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 0.65, sy * 0.4, 0, 0.08, 0.08, 0.8, "log")
    k.box(0, 0, 0.0, 1.2, 0.06, 0.06, "log")
    k.box(0, 0, 0.87, 1.0, 0.7, 0.015, "sail")
    k.box(-0.2, 0.1, 0.885, 0.4, 0.04, 0.01, "red")
    k.box(0.15, -0.1, 0.885, 0.04, 0.3, 0.01, "red")
    k.cyl(0.6, -0.3, 0.92, 0.04, 0.5, "sail", seg=6, axis="y")
    k.box(-0.55, 0.3, 0.87, 0.08, 0.08, 0.1, "yellow")
