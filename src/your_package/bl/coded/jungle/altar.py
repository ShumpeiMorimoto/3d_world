from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE, block, mask, moss_cap
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("altar", "structure", (2.8, 2.8, 1.8))


def build(k: Kit) -> None:
    block(k, 2.8, 2.8, 0.0, 0.5, 1, 1.4)
    block(k, 2.2, 2.2, 0.5, 0.6, 1, 1.1, color=MSTONE)
    k.box(0, 0, 1.1, 2.4, 2.4, 0.3, STONE)
    k.cyl(0, 0, 1.4, 0.7, 0.18, DARK, seg=8)
    k.cyl(0, 0, 1.5, 0.45, 0.25, "ochre", seg=8, r2=0.3)
    for f in "fbls":
        mask(k, f, 1.1, 0.0, 0.55, 0.5)
    moss_cap(k, 9, 1.0, 0.9, 0.2, (0.7, 0.8, 1.4))
