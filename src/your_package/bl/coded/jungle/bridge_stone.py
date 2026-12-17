from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE, block, moss_cap
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bridge_stone", "structure", (8.0, 3.0, 1.8))


def build(k: Kit) -> None:
    for s in (-1, 1):
        block(k, 2.0, 3.0, 0.0, 1.4, 2, 1.0, "fb", x=s * 3.0)
    k.box(0, 0, 1.0, 4.0, 2.4, 0.4, STONE, top=(3.2, 2.4))
    k.box(0, 0, 1.4, 8.0, 2.6, 0.3, MSTONE)
    for s in (-1, 1):
        k.box(0, s * 1.2, 1.7, 8.0, 0.3, 0.1, DARK)
        for x in (-3.6, -1.2, 1.2, 3.6):
            k.box(x, s * 1.2, 1.7, 0.3, 0.3, 0.1, STONE)
    moss_cap(k, 12, 2.4, 1.4, 0.2, (-0.8, 0.3, 1.7))
