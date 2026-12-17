from your_package.bl.coded.jungle._stone import (
    DARK,
    MSTONE,
    ROCKT,
    STONE,
    column,
    face_box,
    frieze,
    mask,
    moss_cap,
    vines,
)  # fmt: skip
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("treasury_entrance", "building", (10.7, 5.8, 7.0))


def build(k: Kit) -> None:
    k.hull(rock_points(31, (10.0, 4.0, 7.0), 26), *ROCKT, at=(0, 0.6, 0))
    k.hull(rock_points(32, (4.0, 3.0, 4.5), 14), "moss", "vine", "ruin_dk", at=(-3.4, 1.0, 3.0))
    k.hull(rock_points(33, (3.4, 2.6, 3.0), 12), "moss", "vine", "ruin_dk", at=(3.6, 1.2, 3.8))
    k.box(0, -1.9, 0, 6.2, 0.9, 5.0, STONE)
    face_box(k, "f", -2.35, 0.0, 0.0, 2.0, 3.4, "char", 0.12)
    face_box(k, "f", -2.35, 0.0, 3.4, 2.4, 0.3, DARK, 0.14)
    for s in (-1, 1):
        column(k, s * 1.9, -2.7, 0.0, 4.3, 0.3)
        mask(k, "f", -2.35, s * 2.4, 1.5, 0.9)
    k.box(0, -2.2, 4.3, 7.2, 1.6, 0.7, MSTONE)
    frieze(k, "f", -3.0, 7.0, 4.4, 0.45, 0.5)
    moss_cap(k, 9, 3.0, 1.6, 0.5, (-1.4, -2.2, 5.0))
    vines(k, "f", -2.35, [-2.8, 2.9, 3.4], 5.0, 3.6)
    vines(k, "b", 2.6, [-3.0, 0.4, 3.2], 6.2, 4.0)
    vines(k, "l", -5.0, [0.0, 0.8], 4.0, 3.0)
    vines(k, "s", 5.0, [0.2, 1.0], 4.0, 3.0)
