from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._vehicle import wheels
from your_package.bl.coded.spec import Spec

SPEC = Spec("truck_small", "vehicle", (1.7, 4.7, 2.2), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0.4, 1.5, 4.6, 0.28, "graphite")
    k.box(0, -1.55, 0.5, 1.7, 1.5, 1.4, "blue", bevel=0.08, top=(1.66, 1.1))
    k.box(0, -1.9, 1.05, 1.62, 0.8, 0.7, "glass_dk", top=(1.5, 0.6))
    k.box(0, 0.95, 0.68, 1.7, 3.2, 1.52, "pearl")
    k.box(0, 0.95, 0.68, 1.74, 3.2, 0.3, "blue")
    k.box(0, 2.56, 0.9, 1.4, 0.06, 1.2, "steel")
    for sx in (-1, 1):
        k.box(sx * 0.65, -2.36, 0.65, 0.3, 0.06, 0.18, "steel")
        k.box(sx * 0.7, 2.58, 0.55, 0.25, 0.06, 0.2, "red")
        k.box(sx * 0.87, -1.45, 0.95, 0.04, 0.7, 0.55, "glass_dk")
    k.box(0, -2.4, 0.4, 1.7, 0.1, 0.18, "graphite")
    wheels(k, 1.5, (-1.6, 1.7), 0.36, 0.22, "graphite", "steel")
