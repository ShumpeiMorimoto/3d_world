from your_package.bl.coded.jungle._stone import (
    DARK,
    MSTONE,
    STONE,
    column,
    face_box,
    frieze,
    moss_cap,
)
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("colonnade_standing", "structure", (7.0, 1.8, 5.0))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 7.0, 1.8, 0.4, STONE)
    for i in range(4):
        column(k, -2.55 + i * 1.7, 0, 0.4, 3.9, 0.34, STONE if i % 2 else MSTONE)
    k.box(0, 0, 4.3, 7.0, 1.2, 0.5, DARK)
    k.box(0, 0, 4.8, 6.6, 1.0, 0.2, MSTONE)
    frieze(k, "f", -0.6, 6.4, 4.4, 0.3, 0.4, STONE)
    face_box(k, "f", -0.9, 0.0, 0.0, 7.0, 0.14, MSTONE, 0.1)
    moss_cap(k, 4, 2.6, 1.0, 0.3, (-1.4, 0, 5.0))
