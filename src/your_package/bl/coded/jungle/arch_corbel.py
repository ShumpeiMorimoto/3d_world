from your_package.bl.coded.jungle._stone import (
    DARK,
    MSTONE,
    STONE,
    block,
    face_box,
    moss_cap,
    moss_drape,
    vines,
)
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("arch_corbel", "structure", (6.25, 1.9, 5.5))
INNER, OUTER, SPRING, COURSE, STEP = 1.6, 3.0, 2.6, 0.45, 0.38


def build(k: Kit) -> None:
    for s in (-1, 1):
        block(k, OUTER - INNER, 1.6, 0.0, SPRING, 3, 1.4, "fb", x=s * (OUTER + INNER) / 2,
              color=STONE if s < 0 else MSTONE)  # fmt: skip
    for i in range(4):
        edge = INNER - STEP * (i + 1)
        wid = OUTER - edge
        for s in (-1, 1):
            k.box(s * (edge + wid / 2), 0, SPRING + COURSE * i, wid, 1.6, COURSE - 0.03,
                  STONE if (i + (s > 0)) % 2 else MSTONE)  # fmt: skip
    top = SPRING + COURSE * 4
    k.box(0, 0, top, 6.0, 1.7, 0.3, DARK)
    k.box(0, 0, top + 0.3, 5.2, 1.5, 0.5, MSTONE)
    face_box(k, "f", 0.85, 0.0, top + 0.3, 0.7, 0.5, "ochre", 0.1)
    face_box(k, "b", -0.85, 0.0, top + 0.3, 0.7, 0.5, "ochre", 0.1)
    moss_cap(k, 61, 2.6, 1.3, 0.3, (-1.2, 0.0, top + 0.8))
    moss_cap(k, 62, 1.8, 1.2, 0.25, (2.0, 0.1, top + 0.8))
    moss_drape(k, "f", -0.85, -1.9, top + 0.6, 1.6, 1.6, 63)
    vines(k, "f", -0.8, [2.4, 2.9], SPRING + 1.7, 2.4)
    vines(k, "b", 0.8, [-2.6], SPRING + 1.7, 2.2)
