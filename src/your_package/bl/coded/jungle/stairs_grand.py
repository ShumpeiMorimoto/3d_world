from your_package.bl.coded.jungle._stone import DARK, MSTONE, STONE, moss_cap
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("stairs_grand", "structure", (4.0, 4.0, 2.0))


def build(k: Kit) -> None:
    n = 8
    for i in range(n):
        k.box(0, -2.0 + 0.5 * (i + 0.5), 0, 3.0, 0.5, 0.25 * (i + 1), STONE if i % 3 else MSTONE)
    for s in (-1, 1):
        k.extrude(
            [(-2.0, 0.0), (2.0, 0.0), (2.0, 2.0), (-2.0, 0.3)],
            "yz",
            s * 1.75 - 0.25,
            s * 1.75 + 0.25,
            DARK,
        )
        moss_cap(k, 20 + s, 0.8, 1.6, 0.3, (s * 1.75, 0.6, 1.9))
    moss_cap(k, 24, 1.2, 0.8, 0.12, (0.4, -1.4, 0.3))
