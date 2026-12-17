from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE, face_box, vines
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("stele", "structure", (1.6, 1.6, 5.0))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.6, 1.6, 0.4, MSTONE)
    k.box(0, 0, 0.4, 1.0, 1.0, 4.0, STONE, top=(0.7, 0.7))
    k.box(0, 0, 4.4, 0.7, 0.7, 0.6, DARK, top=(0.0, 0.0))
    for f, pl in (("f", -0.5), ("b", 0.5), ("l", -0.5), ("s", 0.5)):
        for j in range(5):
            face_box(
                k,
                f,
                pl * 0.9,
                0.0 if j % 2 else 0.12,
                0.8 + j * 0.65,
                0.3 + 0.12 * (j % 3),
                0.28,
                DARK,
                0.08,
            )
    vines(k, "f", -0.5, [-0.2], 3.0, 2.2)
