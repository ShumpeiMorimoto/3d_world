from your_package.bl.coded.cove._cliff import variant
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cliff_block_c", "rock", (8.0, 6.5, 4.9))


def build(k: Kit) -> None:
    variant(k, 0.68, False, (51, 52, 53))
