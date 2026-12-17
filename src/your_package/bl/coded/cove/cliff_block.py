from your_package.bl.coded.cove._rock import DARK, LIGHT, MID, chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cliff_block", "rock", (8.0, 6.5, 7.2))
BODY = [
    (-4, 3, 0), (4, 3, 0), (-4, -3.0, 0), (4, -2.6, 0), (-1.5, -3.5, 0), (2, -3.3, 0),
    (-4, 3, 5.8), (4, 3, 6.4), (-4, -2.4, 4.6), (4, -2.8, 5.2),
    (-2.4, 3, 7.0), (1.2, 3, 7.2), (-1.8, -1.2, 6.6), (2.2, -0.6, 6.9),
    (-1.2, -3.4, 3.6), (1.8, -3.5, 4.4),
]  # fmt: skip


def build(k: Kit) -> None:
    k.hull(BODY, LIGHT, MID, DARK)
    chunk(k, 32, (2.6, 2.4, 1.2), at=(1.0, 0.4, 5.6), n=12)
    chunk(k, 33, (2.6, 1.4, 2.6), at=(-2.4, -2.6, 0.0), n=12)
    chunk(k, 34, (3.0, 1.6, 2.2), at=(1.6, -2.7, 0.0), n=12)
