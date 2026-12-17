from your_package.bl.coded.jungle._stone import DARK, MSTONE, ROCKT, STONE, block, moss_cap, vines
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("wall_broken", "structure", (4.09, 2.5, 2.7))


def build(k: Kit) -> None:
    block(k, 4.0, 1.0, 0.0, 1.1, 1, 1.3)
    block(k, 1.7, 1.0, 1.1, 1.3, 1, 1.3, x=-1.15, color=MSTONE)
    block(k, 1.2, 1.0, 1.1, 0.7, 1, 1.3, x=0.6, color=STONE)
    k.box(1.6, 0, 1.1, 0.6, 0.9, 0.3, DARK)
    k.hull(rock_points(41, (1.0, 0.9, 0.5), 10), *ROCKT, at=(1.0, -0.9, 0.0))
    k.hull(rock_points(42, (0.8, 0.7, 0.4), 9), *ROCKT, at=(-1.6, 0.8, 0.0))
    moss_cap(k, 3, 1.8, 1.2, 0.3, (-1.15, 0.0, 2.4))
    vines(k, "f", -0.5, [-1.6, 0.4], 2.4, 1.8)
