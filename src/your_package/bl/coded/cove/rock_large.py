from your_package.bl.coded.cove._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_large", "rock", (6.45, 5.01, 4.4))


def build(k: Kit) -> None:
    chunk(k, 21, (5.0, 4.4, 4.4), at=(-0.6, 0.2, 0.0), n=26, lean=(0.25, -0.1))
    chunk(k, 8, (3.0, 2.8, 2.4), at=(1.95, -1.1, 0.0), n=22, lean=(-0.2, 0.0))
    chunk(k, 4, (2.2, 2.0, 1.6), at=(-1.5, 1.5, 0.0), n=20, rz=1.0)
