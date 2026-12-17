from your_package.bl.coded.jungle._stone import (
    DARK,
    MSTONE,
    ROCKT,
    STONE,
    block,
    face_box,
    mask,
    moss_cap,
    vines,
)  # fmt: skip
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("gate_ruin", "building", (10.0, 3.5, 8.0))


def build(k: Kit) -> None:
    for s in (-1, 1):
        block(k, 2.8, 3.2, 0.0, 6.4, 4, 1.4, x=s * 3.6, color=STONE if s < 0 else MSTONE)
        k.box(s * 3.6, 0, 0, 3.2, 3.5, 0.5, DARK)
        for f in "fb":
            mask(k, f, 1.6, s * 3.6, 3.0, 1.2)
        for f, pl in (("l", 3.6 * s - 1.4), ("s", 3.6 * s + 1.4)):
            face_box(k, f, pl, 0.0, 4.4, 1.0, 1.2, "vine", 0.1)
    block(k, 5.6, 2.8, 6.0, 1.4, 1, 1.6, x=-2.2)
    k.box(-2.2, 0, 7.4, 5.6, 3.0, 0.4, DARK)
    moss_cap(k, 5, 2.6, 2.2, 0.7, (-3.4, 0.2, 7.8))
    k.hull(rock_points(21, (2.4, 2.0, 1.1), 12), *ROCKT, at=(1.6, -0.4, 0.0))
    k.hull(rock_points(22, (1.6, 1.4, 0.8), 10), *ROCKT, at=(-0.9, 0.7, 0.0))
    k.hull(rock_points(23, (1.8, 1.6, 0.9), 10), *ROCKT, at=(2.6, 0.9, 6.4))
    vines(k, "f", 1.6, [-4.6, -2.9, 2.8, 4.4], 6.4, 4.0)
    vines(k, "b", 1.6, [-4.5, -2.4, 3.0], 6.4, 3.6)
