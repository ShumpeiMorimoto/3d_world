from your_package.bl.coded.fine._car_build import car_body
from your_package.bl.coded.fine._car_cabin import cabin
from your_package.bl.coded.fine._car_paint import WHITE
from your_package.bl.coded.fine._car_shapes import CAB, CAB_PILLARS
from your_package.bl.coded.fine._car_trim import bumpers, doors, grille, lamps, mirrors, plates
from your_package.bl.coded.fine._car_wheels import wheels
from your_package.bl.coded.fine._truck_parts import cargo, chassis, deflector, rear_end, rear_wheels
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("truck_small", "vehicle", (1.9, 5.7, 2.6), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    car_body(k, CAB, WHITE)
    cabin(k, CAB, WHITE, CAB_PILLARS)
    wheels(k, CAB, WHITE)
    lamps(k, CAB)
    bumpers(k, CAB, WHITE)
    grille(k, CAB)
    mirrors(k, CAB, WHITE)
    doors(k, CAB)
    plates(k, CAB)
    for sx in (-1, 1):
        k.box(sx * 0.872, -1.72, 1.0, 0.012, 1.1, 0.1, "car_bl")
    chassis(k)
    rear_wheels(k)
    cargo(k)
    deflector(k)
    rear_end(k)
