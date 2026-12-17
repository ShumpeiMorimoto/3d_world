from your_package.bl.coded.jungle._pyramid import tier
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pyramid_mid", "building", (15.3, 19.6, 6.8))


def build(k: Kit) -> None:
    tier(k, 14.0, 0.0, 35, lo=2.2, hi=3.4, back_cell=3.0, caps=1, drip=2)
    tier(k, 9.0, 3.0, 47, lo=2.0, hi=3.0, back_cell=3.0, caps=1, drip=2)
