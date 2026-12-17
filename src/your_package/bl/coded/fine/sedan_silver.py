from your_package.bl.coded.fine._car_build import build_car
from your_package.bl.coded.fine._car_paint import SILVER
from your_package.bl.coded.fine._sedan_shape import SEDAN, SEDAN_PILLARS
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("sedan_silver", "vehicle", (2.0, 4.7, 1.45), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    build_car(k, SEDAN, SILVER, SEDAN_PILLARS)
