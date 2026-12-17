from your_package.bl.coded.cove._parts import door, plank_walls, windows
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.spec import Spec

SPEC = Spec("hut_a", "building", (5.6, 5.4, 4.5))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 5.0, 4.0, 0.5, "stone")
    plank_walls(k, 4.8, 3.8, 0.5, 2.4, "plank", "dbrown", 3)
    door(k, -1.9, 0, "teal", "red", 1.1, 2.0)
    windows(k, 4.8, 3.8, 1.2, "teal", "char", 2, 2, door_x=0)
    gable_roof(
        k, 0, 0, 2.9, 4.8, 3.8, 1.6, "thatch", over=0.4, ridge_color="dbrown", wall_color="plank"
    )
    k.box(0, -2.5, 0, 3.0, 1.2, 0.4, "driftwood")
    k.box(1.8, -2.5, 0.4, 0.3, 0.3, 0.3, "dbrown")
