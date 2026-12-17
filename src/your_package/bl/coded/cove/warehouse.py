from your_package.bl.coded.cove._parts import door, plank_walls, windows
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("warehouse", "building", (12.6, 7.6, 6.1))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 12.2, 7.2, 0.7, "stone")
    plank_walls(k, 11.8, 6.8, 0.7, 3.4, "driftwood", "dbrown", 3)
    door(k, -3.4, -2.2, "dbrown", "brown", 2.2, 2.8)
    door(k, -3.4, 2.2, "dbrown", "brown", 2.2, 2.8)
    windows(k, 11.8, 6.8, 3.0, "dbrown", "char", 5, 2, ww=0.8, wh=0.7)
    gable_roof(
        k,
        0,
        0,
        4.1,
        6.8,
        11.8,
        2.0,
        "thatch",
        over=0.4,
        ridge="x",
        ridge_color="dbrown",
        wall_color="driftwood",
    )
