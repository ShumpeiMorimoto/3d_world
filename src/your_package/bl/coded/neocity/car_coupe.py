from your_package.bl.coded.neocity._car import car
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("car_coupe", "vehicle", (2.04, 4.38, 1.75), symmetric=True)


def build(k: Kit) -> None:
    car(k, 1.9, 4.3, 0.65, 0.65, "yellow", "cyan", "magenta")
