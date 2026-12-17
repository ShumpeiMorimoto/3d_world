from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._rock import chunk
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_medium", "rock", (3.6, 2.6, 2.1))


def build(k: Kit) -> None:
    chunk(k, 33, (2.6, 2.4, 2.1), at=(-0.3, 0.1, 0), n=26)
    chunk(k, 8, (1.4, 1.2, 0.9), at=(1.3, -0.7, 0), n=14)
