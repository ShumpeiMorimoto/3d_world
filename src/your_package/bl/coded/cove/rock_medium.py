from your_package.bl.coded.cove._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_medium", "rock", (2.81, 2.61, 2.25))


def build(k: Kit) -> None:
    chunk(k, 11, (2.81, 2.61, 2.25), n=24, lean=(-0.2, 0.1))
    chunk(k, 5, (1.1, 1.0, 0.8), at=(0.9, -0.8, 0.0), n=16)
