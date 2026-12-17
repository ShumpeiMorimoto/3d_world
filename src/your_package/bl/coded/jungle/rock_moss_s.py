from your_package.bl.coded.jungle._rock import chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rock_moss_s", "rock", (1.2, 1.1, 0.8))


def build(k: Kit) -> None:
    chunk(k, 101, (1.0, 0.95, 0.8), (-0.08, 0.05, 0.0), n=30, lean=(0.1, 0.0))
    chunk(k, 108, (0.5, 0.44, 0.34), (0.42, -0.3, 0.0), n=14)
