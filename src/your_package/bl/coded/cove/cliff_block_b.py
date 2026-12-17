from your_package.bl.coded.cove._cliff import variant
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cliff_block_b", "rock", (8.0, 6.5, 9.7))


def build(k: Kit) -> None:
    variant(k, 1.35, True, (41, 42, 43))
