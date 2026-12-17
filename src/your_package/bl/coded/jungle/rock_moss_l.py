from your_package.bl.coded.jungle._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_moss_l", "rock", (5.0, 4.0, 3.4))


def build(k: Kit) -> None:
    chunk(k, 104, (4.4, 3.6, 3.2), n=28, lean=(0.3, 0.1))
    chunk(k, 105, (2.0, 1.8, 1.4), (1.6, -1.2, 0.0), n=14)
    chunk(k, 106, (1.8, 1.6, 1.0), (-1.8, 1.2, 0.0), n=12)
    chunk(k, 107, (1.6, 1.4, 0.5), (0.2, 0.2, 3.0), n=10, trio=("vine", "vine", "moss"))
