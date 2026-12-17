from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._peak import summit
from your_package.bl.coded.spec import Spec

SPEC = Spec("peak_b", "rock", (92.8, 54.5, 46.0))


def build(k: Kit) -> None:
    summit(k, 15, 50.0, 44.0, 46.0, cx=-14.0)
    summit(k, 21, 44.0, 40.0, 34.0, cx=22.0, cy=-6.0)
    summit(k, 30, 26.0, 24.0, 20.0, cx=-34.0, cy=12.0)
