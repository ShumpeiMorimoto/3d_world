from your_package.bl.coded.cove._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_small", "rock", (1.12, 1.1, 0.9))


def build(k: Kit) -> None:
    chunk(k, 3, (1.12, 1.1, 0.9), n=18, lean=(0.15, 0.0))
