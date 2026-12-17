from your_package.bl.coded.jungle._pyramid import pillars, tier
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pyramid_base", "building", (25.4, 30.6, 4.0))


def build(k: Kit) -> None:
    tier(k, 24.0, 0.0, 11, caps=3, drip=2)
    pillars(k, -14.9)
