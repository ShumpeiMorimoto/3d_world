from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("hoverbike", "vehicle", (1.2, 2.5, 1.15), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.4, 2.0, 0.2, "graphite", bevel=0.05)
    k.extrude([(-1.2, 0.3), (-0.4, 0.9), (0.9, 0.9), (1.2, 0.3)], "yz", -0.3, 0.3, "pearl")
    k.box(0, 0.4, 0.9, 0.4, 0.8, 0.12, "navy", bevel=0.04)
    k.box(0, -0.55, 0.9, 0.4, 0.6, 0.3, "glass_dk", bevel=0.06, top=(0.2, 0.3))
    k.box(0, 1.2, 0.5, 0.8, 0.1, 0.25, "magenta")
    k.box(0, -1.2, 0.4, 0.5, 0.1, 0.1, "cyan")
    for sx in (-1, 1):
        k.cyl(sx * 0.4, 0.6, 0.0, 0.2, 0.2, "cyan", seg=10)
        k.box(sx * 0.4, 0.6, 0.2, 0.1, 0.1, 0.3, "graphite")
