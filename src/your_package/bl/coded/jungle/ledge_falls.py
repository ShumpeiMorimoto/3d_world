from your_package.bl.coded.jungle._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("ledge_falls", "rock", (7.0, 5.0, 3.4))


def build(k: Kit) -> None:
    chunk(k, 131, (7.0, 2.6, 3.4), (0, 1.2, 0), n=22)
    chunk(k, 132, (6.0, 2.2, 2.2), (0, -0.2, 0), n=20)
    chunk(k, 133, (5.0, 1.8, 1.2), (0.3, -1.5, 0), n=16)
    chunk(k, 134, (1.8, 1.6, 2.0), (-3.0, -0.8, 0), n=12)
    chunk(k, 135, (1.6, 1.4, 1.5), (3.1, -0.6, 0), n=12)
