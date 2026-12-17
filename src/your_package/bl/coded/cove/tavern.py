from your_package.bl.coded.cove._parts import door, plank_walls, windows
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("tavern", "building", (11.0, 10.0, 9.6))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 10.2, 8.2, 0.6, "stone")
    plank_walls(k, 9.6, 7.6, 0.6, 3.0, "plank", "dbrown", 3)
    plank_walls(k, 10.4, 8.4, 3.6, 3.0, "driftwood", "dbrown", 3)
    door(k, -3.8, 0, "dbrown", "red", 1.5, 2.3)
    windows(k, 9.6, 7.6, 1.3, "dbrown", "char", 3, 2, door_x=0)
    windows(k, 10.4, 8.4, 4.3, "dbrown", "char", 4, 3)
    gable_roof(
        k,
        0,
        0,
        6.6,
        8.4,
        10.4,
        2.4,
        "thatch",
        ridge="x",
        ridge_color="dbrown",
        wall_color="driftwood",
    )
    k.box(3.5, 1.5, 6.0, 1.0, 1.0, 3.6, "stone")
    k.box(-3.8, -4.6, 5.2, 0.12, 0.8, 0.12, "dbrown")
    k.box(-3.8, -4.9, 4.4, 0.1, 1.2, 0.8, "red")
    k.box(-3.8, -4.97, 4.7, 0.05, 0.6, 0.2, "yellow")
