from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("maglev_car", "vehicle", (3.0, 18.0, 3.7), symmetric=True)


def build(k: Kit) -> None:
    for y in (-6.0, 6.0):
        k.box(0, y, 0.0, 2.4, 2.4, 0.5, "graphite", bevel=0.05)
    k.box(0, 0, 0.5, 3.0, 15.0, 2.9, "pearl", bevel=0.2)
    for y in (-7.5, 7.5):
        k.box(0, y, 0.5, 2.8, 3.0, 2.8, "glass_dk", bevel=0.1, top=(2.2, 0.4))
    k.box(0, 0, 3.35, 2.4, 14.0, 0.35, "silver", bevel=0.05)
    for sx in (-1, 1):
        k.box(sx * 1.51, 0, 2.0, 0.05, 13.0, 0.9, "glass_dk")
        k.box(sx * 1.51, 0, 1.2, 0.05, 14.0, 0.3, "cyan")
        for y in (-4.5, 0.0, 4.5):
            k.box(sx * 1.52, y, 0.7, 0.05, 1.1, 2.0, "magenta")
