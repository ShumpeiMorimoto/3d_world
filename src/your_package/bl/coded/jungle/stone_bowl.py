from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("stone_bowl", "structure", (1.8, 1.8, 1.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.6, 0.3, DARK, seg=8)
    k.cyl(0, 0, 0.3, 0.5, 0.35, MSTONE, seg=8, r2=0.85)
    k.cyl(0, 0, 0.65, 0.9, 0.3, STONE, seg=8, r2=0.9)
    k.cyl(0, 0, 0.93, 0.7, 0.05, "mud", seg=8)
    k.box(0.5, 0.3, 0.95, 0.12, 0.12, 0.05, "yellow")
