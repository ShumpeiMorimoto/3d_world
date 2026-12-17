from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE, mask
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("mask_pillar", "structure", (1.6, 1.6, 3.6))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.6, 1.6, 0.3, DARK)
    k.box(0, 0, 0.3, 1.3, 1.3, 2.9, STONE)
    for f, pl in (("f", -0.65), ("b", 0.65), ("l", -0.65), ("s", 0.65)):
        mask(k, f, pl, 0.0, 0.5, 1.0)
        mask(k, f, pl, 0.0, 1.9, 1.0)
    k.box(0, 0, 3.2, 1.6, 1.6, 0.4, MSTONE, top=(1.0, 1.0))
