from dataclasses import replace

from your_package.bl.coded.fine._car_build import build_car
from your_package.bl.coded.fine._car_paint import NAVY
from your_package.bl.coded.fine._car_shape import lin
from your_package.bl.coded.fine._sedan_shape import SEDAN, SEDAN_PILLARS
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("taxi", "vehicle", (2.0, 4.7, 1.55), symmetric=True, grade="fine")
TAXI = replace(SEDAN, fin_y=None)


def build(k: Kit) -> None:
    build_car(k, TAXI, NAVY, SEDAN_PILLARS)
    top = lin(TAXI.roof, 0.3)
    k.box(0, 0.3, top - 0.01, 0.34, 0.2, 0.035, "graphite", bevel=0.01)
    k.box(0, 0.3, top + 0.025, 0.5, 0.2, 0.13, "lamp_amber", bevel=0.03, top=(0.42, 0.17))
    for sx in (-1, 1):
        k.box(sx * 0.912, -0.03, 0.50, 0.012, 1.8, 0.07, "car_yl")
        k.box(sx * 0.912, -0.03, 0.62, 0.012, 1.8, 0.02, "car_wh")
