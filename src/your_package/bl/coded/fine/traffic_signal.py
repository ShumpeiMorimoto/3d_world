from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._signal_lamp import lamp
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("traffic_signal", "prop", (5.3, 0.5, 6.5), symmetric=False, grade="fine")

HEAD_X = 3.4
HEAD_Z = 5.05
ARM = [(0.0, 5.75), (0.0, 6.05), (0.5, 6.26), (2.6, 6.21), (5.0, 6.12)]
ARM_R = [0.1, 0.095, 0.07, 0.06, 0.05]


def build(k: Kit) -> None:
    k.lathe(
        [
            (0, 0),
            (0.25, 0),
            (0.25, 0.06),
            (0.19, 0.2),
            (0.14, 0.56),
            (0.12, 3.0),
            (0.1, 6.0),
            (0, 6.0),
        ],
        "silver",
        seg=8,
    )
    k.lathe([(0, 6.0), (0.12, 6.0), (0.14, 6.2), (0, 6.5)], "steel", seg=8)
    for z in (0.56, 4.6):
        k.lathe([(0, z), (0.16, z), (0.16, z + 0.05), (0, z + 0.05)], "steel", seg=8)
    k.tube([(x, 0.0, z) for x, z in ARM], ARM_R, "silver", seg=6, curve=1)
    k.tube([(0.08, 0.0, 5.4), (1.5, 0.0, 6.2)], 0.035, "steel", seg=6)
    head = rrect(HEAD_X - 1.15, HEAD_X + 1.15, HEAD_Z, HEAD_Z + 0.7, 0.1)
    k.extrude(head, "xz", -0.15, 0.15, "graphite", bevel=0.02)
    for dx, c in ((-0.75, "cyan"), (0.0, "yellow"), (0.75, "red")):
        lamp(k, HEAD_X + dx, HEAD_Z + 0.35, -0.15, c, 0.26, 0.17)
    for dx in (-0.7, 0.7):
        k.tube([(HEAD_X + dx, 0.0, 6.2), (HEAD_X + dx, 0.0, HEAD_Z + 0.7)], 0.04, "steel", seg=6)
