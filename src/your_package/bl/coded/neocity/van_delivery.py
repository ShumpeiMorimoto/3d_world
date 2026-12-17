from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("van_delivery", "vehicle", (2.4, 5.65, 2.4), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0.3, 0.2, 1.9, 5.2, 0.3, "graphite")
    k.box(0, 0.9, 0.45, 2.2, 3.6, 1.9, "pearl", bevel=0.12)
    k.box(0, 0.9, 1.0, 2.24, 3.2, 0.28, "orange")
    k.box(0, -2.0, 0.45, 2.2, 1.9, 1.2, "pearl", bevel=0.12, top=(2.0, 1.2))
    k.box(0, -2.97, 1.0, 1.8, 0.06, 0.7, "glass_dk")
    k.box(0, -2.97, 0.62, 1.6, 0.06, 0.14, "cyan")
    k.box(0, 2.72, 0.7, 1.8, 0.06, 0.14, "cyan")
    for sx in (-1, 1):
        k.box(sx * 1.11, -2.0, 1.1, 0.04, 1.0, 0.5, "glass_dk")
        for y in (-2.0, 1.6):
            k.cyl(sx * 1.0 - 0.15, y, 0.42, 0.42, 0.3, "graphite", seg=10, axis="x")
            k.cyl(sx * 1.0 - 0.15 + 0.12 * sx, y, 0.42, 0.2, 0.3, "silver", seg=8, axis="x")
