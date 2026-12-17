from your_package.bl.coded.jungle._stone import (
    DARK,
    MSTONE,
    STONE,
    block,
    column,
    face_box,
    frieze,
    mask,
    moss_cap,
    vines,
)  # fmt: skip
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("temple_small", "building", (10.0, 8.0, 6.0))


def build(k: Kit) -> None:
    block(k, 10.0, 8.0, 0.0, 0.8, 1, 2.0)
    block(k, 7.6, 5.6, 0.8, 3.6, 3, 1.9, color=MSTONE)
    face_box(k, "f", 2.8, 0.0, 0.8, 1.6, 2.6, "char", 0.12)
    for s in (-1, 1):
        column(k, s * 1.5, -3.4, 0.8, 3.6, 0.28)
        mask(k, "l" if s < 0 else "s", 3.8, 0.0, 1.5, 1.1)
    mask(k, "b", 2.8, 0.0, 1.5, 1.1)
    for f, plane, ln in (("f", 2.8, 7.6), ("b", 2.8, 7.6), ("l", 3.8, 5.6), ("s", 3.8, 5.6)):
        frieze(k, f, plane if f in "fb" else plane - 1.0, ln, 3.7, 0.4, 0.5)
    k.box(0, 0, 4.4, 8.6, 6.6, 0.5, DARK)
    k.box(0, 0, 4.9, 7.8, 5.8, 1.1, STONE, top=(4.2, 3.2))
    moss_cap(k, 7, 3.4, 2.6, 0.5, (0.8, 0.4, 6.0))
    vines(k, "f", 2.8, [-3.2, 3.3], 4.4, 3.2)
    vines(k, "l", 3.8, [-2.0, 1.8], 4.4, 3.0)
