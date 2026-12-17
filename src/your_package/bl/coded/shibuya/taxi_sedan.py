from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._vehicle import wheels
from your_package.bl.coded.spec import Spec

SPEC = Spec("taxi_sedan", "vehicle", (1.8, 4.7, 1.75), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0.25, 1.7, 4.5, 0.2, "graphite")
    k.box(0, 0, 0.4, 1.8, 4.7, 0.65, "navy", bevel=0.1, top=(1.7, 4.6))
    k.box(0, 0.15, 1.05, 1.62, 2.7, 0.45, "glass_dk", bevel=0.05, top=(1.3, 1.9))
    k.box(0, 0.15, 1.46, 1.4, 2.0, 0.07, "navy")
    k.box(0, 0.1, 1.53, 0.7, 0.28, 0.22, "yellow")
    for sx in (-1, 1):
        k.box(sx * 0.7, -2.36, 0.6, 0.4, 0.06, 0.18, "pearl")
        k.box(sx * 0.7, 2.36, 0.6, 0.4, 0.06, 0.15, "red")
        k.box(sx * 0.91, 0.1, 0.7, 0.04, 2.2, 0.08, "yellow")
    k.box(0, -2.37, 0.3, 1.7, 0.1, 0.18, "graphite")
    k.box(0, 2.37, 0.3, 1.7, 0.1, 0.18, "graphite")
    wheels(k, 1.64, (-1.45, 1.4), 0.33, 0.22, "graphite", "pearl")
