from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._vehicle import wheels
from your_package.bl.coded.spec import Spec

SPEC = Spec("car_kei", "vehicle", (1.48, 3.4, 1.65), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0.22, 1.4, 3.2, 0.2, "graphite")
    k.box(0, 0, 0.35, 1.48, 3.4, 0.6, "mint", bevel=0.08, top=(1.44, 3.3))
    k.box(0, 0.05, 0.95, 1.4, 2.7, 0.62, "glass_dk", bevel=0.05, top=(1.3, 2.3))
    k.box(0, 0.05, 1.55, 1.36, 2.3, 0.08, "mint")
    for sx in (-1, 1):
        k.box(sx * 0.5, -1.71, 0.55, 0.3, 0.06, 0.2, "pearl")
        k.box(sx * 0.55, 1.71, 0.55, 0.22, 0.06, 0.2, "red")
    k.box(0, -1.71, 0.35, 1.48, 0.1, 0.16, "graphite")
    wheels(k, 1.38, (-1.1, 1.05), 0.28, 0.17, "graphite", "pearl")
