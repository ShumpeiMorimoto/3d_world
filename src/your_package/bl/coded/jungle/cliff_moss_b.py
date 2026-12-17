from your_package.bl.coded.jungle._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cliff_moss_b", "rock", (6.0, 6.0, 9.0))


def build(k: Kit) -> None:
    chunk(k, 121, (6.0, 5.6, 5.6), (0, 0, 0), n=28, lean=(0.1, 0.1))
    chunk(k, 122, (4.0, 3.8, 5.0), (0.4, -0.2, 4.0), n=24, lean=(-0.1, 0.0))
    chunk(k, 123, (2.4, 2.2, 2.4), (-0.4, 0.2, 6.6), n=14, lean=(0.1, 0.0))
    chunk(k, 124, (2.2, 2.0, 1.2), (2.0, 1.8, 0.0), n=10)
