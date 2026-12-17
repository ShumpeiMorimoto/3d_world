from your_package.bl.coded.jungle._pyramid import tier
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pyramid_terrace", "building", (20.2, 24.6, 4.0))


def build(k: Kit) -> None:
    tier(k, 19.0, 0.0, 23, lo=2.4, hi=3.6, caps=3, drip=3)
