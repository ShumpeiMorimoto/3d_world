from your_package.bl.coded.jungle._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cliff_moss_a", "rock", (8.0, 5.0, 7.0))


def build(k: Kit) -> None:
    chunk(k, 111, (8.0, 4.4, 5.0), (0, 0, 0), n=30, lean=(0.0, 0.25))
    chunk(k, 112, (4.6, 3.4, 3.0), (-1.4, 0.4, 4.0), n=20, lean=(0.0, 0.1))
    chunk(k, 113, (3.2, 2.6, 1.8), (2.4, 0.2, 4.0), n=14)
    chunk(k, 114, (3.0, 1.6, 1.4), (0.8, -1.6, 0.0), n=12)
