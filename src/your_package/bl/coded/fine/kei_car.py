from your_package.bl.coded.fine._car_build import build_car
from your_package.bl.coded.fine._car_paint import SKY
from your_package.bl.coded.fine._car_shapes import KEI, KEI_PILLARS
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("kei_car", "vehicle", (1.6, 3.4, 1.75), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    build_car(k, KEI, SKY, KEI_PILLARS)
