from your_package.bl.coded.cove._parts import plank_walls, stilts, windows
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("hut_b", "building", (4.8, 6.05, 5.4))


def build(k: Kit) -> None:
    stilts(k, 4.6, 4.0, 1.0, "driftwood", mid=True)
    k.box(0, 0, 1.0, 4.6, 4.0, 0.3, "driftwood")
    plank_walls(k, 4.2, 3.6, 1.3, 2.5, "plank", "dbrown", 3)
    k.extrude([(-1.8, 3.8), (1.8, 3.8), (1.8, 5.0), (-1.8, 3.92)], "yz", -2.1, 2.1, "plank")
    k.extrude([(-2.2, 3.85), (2.2, 5.17), (2.2, 5.37), (-2.2, 4.05)], "yz", -2.4, 2.4, "thatch")
    k.box(0, -2.0, 1.3, 1.1, 0.08, 2.0, "red")
    windows(k, 4.2, 3.6, 2.3, "teal", "char", 2, 2, ww=0.8, wh=0.9, door_x=0, x=0, y=0)
    for i in range(5):
        k.box(0, -3.65 + 0.4 * i, 0, 1.0, 0.4, 0.24 * (i + 1) + 0.06, "driftwood")
