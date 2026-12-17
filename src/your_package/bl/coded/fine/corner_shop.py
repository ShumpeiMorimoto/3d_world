from your_package.bl.coded.fine._shop_front import front
from your_package.bl.coded.fine._shop_roof import gutters, roof
from your_package.bl.coded.fine._shop_wall import back, base_and_joints, sides
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("corner_shop", "building", (8.2, 7.1, 5.0), symmetric=False, grade="fine")


def build(k: Kit) -> None:
    base_and_joints(k)
    roof(k)
    gutters(k)
    front(k)
    sides(k)
    back(k)
