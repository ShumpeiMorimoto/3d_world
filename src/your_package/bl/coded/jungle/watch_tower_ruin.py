from your_package.bl.coded.jungle._stone import (
    DARK,
    MSTONE,
    STONE,
    block,
    face_box,
    frieze,
    moss_cap,
    moss_drape,
    vines,
)  # fmt: skip
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("watch_tower_ruin", "tower", (5.4, 5.4, 14.9))


def build(k: Kit) -> None:
    block(k, 5.0, 5.0, 0.0, 5.0, 3, 2.0)
    k.box(0, 0, 5.0, 5.4, 5.4, 0.3, DARK)
    block(k, 4.4, 4.4, 5.3, 4.7, 3, 1.8, color=MSTONE)
    k.box(0, 0, 10.0, 4.8, 4.8, 0.3, DARK)
    block(k, 3.8, 3.8, 10.3, 2.0, 2, 1.8)
    k.box(-0.95, 0, 12.3, 1.9, 3.8, 1.7, STONE)
    k.box(0.95, 0, 12.3, 1.9, 3.8, 0.7, STONE)
    for side, pl in (("front", -2.2), ("back", 2.2), ("left", -2.2), ("right", 2.2)):
        openings(k, side, pl, [0.0], 6.6, 0.6, 1.5, DARK, "char")
        openings(k, side, pl * 0.86 + 0.0, [0.0], 11.0, 0.5, 1.0, DARK, "char")
    for f, pl in (("f", -2.5), ("b", 2.5), ("l", -2.5), ("s", 2.5)):
        frieze(k, f, pl, 4.6, 1.2, 0.4, 0.5)
        face_box(k, f, pl, 0.0, 0.0, 0.5, 5.0, MSTONE, 0.18)
    k.box(-1.5, -1.0, 14.0, 0.9, 0.8, 0.5, MSTONE)
    k.box(-0.5, 1.2, 14.0, 0.7, 0.9, 0.9, DARK)
    k.box(0.3, -1.2, 13.0, 0.8, 0.7, 0.4, STONE)
    for f, pl in (("f", -2.5), ("s", 2.5)):
        face_box(k, f, pl, 0.0, 3.1, 4.6, 0.3, "ochre", 0.12)
    moss_drape(k, "f", -1.9, 0.9, 13.0, 1.8, 2.4, 14)
    moss_cap(k, 13, 2.2, 2.0, 0.5, (0.9, 0.2, 13.0))
    vines(k, "f", -2.5, [-1.8, 1.6], 5.0, 5.0)
    vines(k, "s", 2.5, [-1.0, 1.4], 5.0, 5.0)
    vines(k, "l", -2.5, [0.8], 5.0, 4.4)
    vines(k, "b", 2.5, [-1.6, 0.4], 5.0, 5.0)
