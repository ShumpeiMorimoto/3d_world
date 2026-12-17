from your_package.bl.coded.neocity._car import car
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("car_sedan", "vehicle", (2.14, 4.88, 2.05), symmetric=True)


def build(k: Kit) -> None:
    car(k, 2.0, 4.8, 0.85, 0.8, "navy", "cyan", "magenta")
