from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._peak import summit
from your_package.bl.coded.spec import Spec

SPEC = Spec("peak_a", "rock", (60.7, 51.9, 40.0))


def build(k: Kit) -> None:
    summit(k, 3, 56.0, 46.0, 40.0)
    summit(k, 8, 30.0, 26.0, 22.0, cx=-16.0, cy=6.0)
