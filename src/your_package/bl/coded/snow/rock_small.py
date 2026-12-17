from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._rock import chunk
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_small", "rock", (1.3, 1.1, 0.85))


def build(k: Kit) -> None:
    chunk(k, 21, (1.3, 1.1, 0.85), n=20)
