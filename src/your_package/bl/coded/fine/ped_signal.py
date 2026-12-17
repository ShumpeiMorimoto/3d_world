from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._signal_lamp import lamp
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("ped_signal", "prop", (0.5, 0.3, 3.0), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    k.lathe(
        [
            (0, 0),
            (0.15, 0),
            (0.15, 0.04),
            (0.115, 0.1),
            (0.085, 0.3),
            (0.065, 0.42),
            (0.06, 2.3),
            (0, 2.3),
        ],
        "silver",
        seg=8,
    )
    for z in (0.4, 1.8):
        k.lathe([(0, z), (0.09, z), (0.09, z + 0.03), (0, z + 0.03)], "steel", seg=8)
    head = rrect(-0.23, 0.23, 2.2, 3.0, 0.06)
    k.extrude(head, "xz", -0.1, 0.1, "graphite", bevel=0.015)
    lamp(k, 0.0, 2.79, -0.1, "red", 0.15, 0.1)
    lamp(k, 0.0, 2.41, -0.1, "cyan", 0.15, 0.1)
    k.box(0, -0.1, 1.15, 0.13, 0.07, 0.24, "yellow", bevel=0.015)
    k.box(0, -0.1, 1.45, 0.11, 0.05, 0.1, "steel", bevel=0.01)
