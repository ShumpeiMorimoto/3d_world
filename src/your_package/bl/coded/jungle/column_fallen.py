from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE, moss_cap
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("column_fallen", "structure", (4.76, 1.17, 1.28))


def build(k: Kit) -> None:
    r = 0.5
    for x, dy, c in ((-1.6, 0.0, STONE), (-0.4, 0.06, MSTONE), (0.8, 0.0, STONE)):
        k.cyl(x, dy, r, r, 1.1, c, seg=8, axis="x")
        k.cyl(x + 0.58, dy, r, r, 0.1, DARK, seg=8, axis="x")
    k.cyl(1.9, 0.12, r, r * 0.9, 1.0, MSTONE, seg=8, axis="x", rz=0.18)
    k.box(2.3, 0.3, 0, 0.5, 0.5, 0.2, DARK)
    moss_cap(k, 8, 2.4, 0.8, 0.28, (-0.6, 0.0, 1.0))
