from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._rock import chunk
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_large", "rock", (7.1, 4.7, 4.4))


def build(k: Kit) -> None:
    chunk(k, 4, (4.8, 4.2, 4.4), at=(0.4, 0.2, 0), n=34, lean=(0.2, 0.0))
    chunk(k, 17, (2.4, 2.0, 1.8), at=(-2.5, -1.4, 0), n=18)
    chunk(k, 29, (2.0, 1.8, 1.4), at=(2.4, -1.5, 0), n=18)
