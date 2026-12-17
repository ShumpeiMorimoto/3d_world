from your_package.bl.coded.jungle._stone import MSTONE, ROCKT, STONE, column, moss_cap
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("colonnade_broken", "structure", (7.0, 2.32, 4.3))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 7.0, 1.8, 0.4, STONE)
    column(k, -2.55, 0, 0.4, 3.9, 0.34, MSTONE)
    column(k, -0.85, 0, 0.4, 2.2, 0.34, STONE)
    k.cyl(0.85, 0, 0.4, 0.34, 0.9, MSTONE, seg=8)
    k.cyl(0.85, 0, 1.3, 0.3, 0.4, STONE, seg=8, r2=0.2)
    column(k, 2.55, 0, 0.4, 3.0, 0.34, MSTONE)
    k.box(-1.6, 0, 3.9, 2.6, 1.2, 0.4, STONE)
    k.cyl(1.9, -0.9, 0.4, 0.3, 1.2, STONE, seg=8, axis="x", rz=0.3)
    k.hull(rock_points(51, (1.2, 0.9, 0.5), 10), *ROCKT, at=(0.2, 0.7, 0.4))
    moss_cap(k, 6, 1.8, 1.2, 0.3, (-0.85, 0, 2.6))
    moss_cap(k, 7, 1.6, 1.4, 0.25, (2.55, 0, 3.4))
