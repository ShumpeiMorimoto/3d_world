from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._vehicle import wheels
from your_package.bl.coded.spec import Spec

SPEC = Spec("car_van", "vehicle", (1.9, 4.8, 2.0), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0.25, 1.8, 4.6, 0.2, "graphite")
    k.box(0, 0, 0.4, 1.9, 4.8, 0.8, "silver", bevel=0.1, top=(1.86, 4.7))
    k.box(0, 0.1, 1.2, 1.84, 4.3, 0.72, "glass_dk", bevel=0.06, top=(1.66, 3.5))
    k.box(0, 0.4, 1.88, 1.66, 3.5, 0.1, "silver")
    for sx in (-1, 1):
        k.box(sx * 0.65, -2.41, 0.78, 0.4, 0.06, 0.2, "pearl")
        k.box(sx * 0.75, 2.41, 0.75, 0.25, 0.06, 0.3, "red")
        k.box(sx * 0.93, 0.5, 1.2, 0.04, 0.1, 0.72, "silver")
        k.box(sx * 0.93, 1.5, 0.5, 0.04, 2.0, 0.08, "steel")
    k.box(0, -2.42, 0.35, 1.9, 0.1, 0.2, "graphite")
    k.box(0, 2.42, 0.35, 1.9, 0.1, 0.2, "graphite")
    wheels(k, 1.8, (-1.55, 1.5), 0.34, 0.2, "graphite", "steel")
