from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._cliff import variant
from your_package.bl.coded.spec import Spec

SPEC = Spec("cliff_block_b", "rock", (8.0, 6.5, 8.2))


def build(k: Kit) -> None:
    variant(k, 1.15, True, (12, 15, 18))
