from your_package.bl.coded.jungle._stone import DARK, MSTONE, block, face_box, moss_cap, vines
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("wall_intact", "structure", (4.2, 1.3, 3.35))


def build(k: Kit) -> None:
    block(k, 4.0, 1.0, 0.0, 2.6, 3, 1.3)
    k.box(0, 0, 2.6, 4.2, 1.2, 0.4, DARK)
    for f in "fb":
        face_box(k, f, 0.5, 0.0, 1.7, 3.8, 0.14, MSTONE, 0.1)
    moss_cap(k, 2, 2.6, 1.3, 0.35, (-0.6, 0.0, 3.0))
    vines(k, "f", -0.5, [-1.4, 0.9], 2.6, 2.2)
    vines(k, "b", 0.5, [1.5], 2.6, 2.0)
