from your_package.bl.coded.jungle._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_moss_m", "rock", (3.1, 2.05, 1.6))


def build(k: Kit) -> None:
    chunk(k, 102, (2.4, 2.0, 1.6), n=32, lean=(0.2, 0.0))
    chunk(k, 103, (1.0, 0.9, 0.7), (1.4, -0.6, 0.0), n=12)
