from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE, face_box, moss_cap
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("glyph_block", "structure", (1.7, 1.7, 1.5))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.7, 1.7, 1.3, STONE)
    k.box(0, 0, 1.3, 1.5, 1.5, 0.2, MSTONE)
    for f, pl in (("f", -0.85), ("b", 0.85), ("l", -0.85), ("s", 0.85)):
        for r in range(3):
            for c in range(3):
                if (r + c) % 2 == 0:
                    face_box(k, f, pl, (c - 1) * 0.5, 0.15 + r * 0.38, 0.3, 0.26, DARK, 0.07)
    moss_cap(k, 14, 1.0, 0.9, 0.2, (0.3, 0.2, 1.5))
