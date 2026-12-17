from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._cabin import cabin, firewood
from your_package.bl.coded.spec import Spec

SPEC = Spec("cabin_l", "building", (10.6, 7.4, 5.4))


def build(k: Kit) -> None:
    cabin(k, 5.0, 6.0, 2.3, 1.8, "red", x=2.0, y=0.0, nf=2, ns=2, door_x=3.0)
    cabin(k, 4.4, 3.6, 2.0, 1.2, "red", ridge="x", x=-3.0, y=-0.4, nf=1, ns=1, chim=False)
    firewood(k, 3.2, 3.5, 1.6)
