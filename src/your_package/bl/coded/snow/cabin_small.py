from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._cabin import cabin, firewood
from your_package.bl.coded.spec import Spec

SPEC = Spec("cabin_small", "building", (5.9, 4.9, 5.0))


def build(k: Kit) -> None:
    cabin(k, 4.2, 3.8, 2.2, 1.5, "red")
    firewood(k, 3.0, 0.3, 1.4, 1.5708)
