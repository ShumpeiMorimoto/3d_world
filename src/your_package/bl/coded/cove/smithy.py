from your_package.bl.coded.cove._parts import laps, plank_walls, windows
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("smithy", "building", (7.2, 5.4, 6.3))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 6.0, 5.0, 1.6, "stone")
    laps(k, 6.0, 5.0, 0, 1.6, "rock_dk", 2)
    plank_walls(k, 5.8, 4.8, 1.6, 1.8, "plank", "dbrown", 2)
    openings(k, "front", -2.5, [0], 0.0, 1.4, 2.2, "dbrown", "brown")
    windows(k, 5.8, 4.8, 2.0, "dbrown", "orange", 2, 2, door_x=0)
    gable_roof(
        k, 0, 0, 3.4, 5.8, 4.8, 1.5, "dbrown", over=0.3, ridge_color="char", wall_color="plank"
    )
    k.box(3.3, 1.0, 0, 1.4, 1.4, 6.0, "stone")
    k.box(3.3, 1.0, 6.0, 1.4, 1.4, 0.3, "rock_dk")
