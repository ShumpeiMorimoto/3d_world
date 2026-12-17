from your_package.bl.coded.fine._car_build import build_car
from your_package.bl.coded.fine._car_paint import WHITE
from your_package.bl.coded.fine._car_shapes import VAN, VAN_PILLARS
from your_package.bl.coded.fine._van_trim import hatch, side_details
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("van", "vehicle", (1.9, 4.65, 1.95), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    build_car(k, VAN, WHITE, VAN_PILLARS)
    side_details(k, VAN)
    hatch(k, VAN)
