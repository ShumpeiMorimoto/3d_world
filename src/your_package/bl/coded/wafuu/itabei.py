from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("itabei", "structure", (4.0, 0.2, 2.0))


def build(k: Kit) -> None:
    for i in range(12):
        k.box(-1.83 + i * 0.333, 0, 0, 0.3, 0.05, 1.9 + (i % 2) * 0.1, "brown" if i % 2 else "clay")
    for z in (0.3, 1.4):
        k.box(0, 0.07, z, 4.0, 0.07, 0.12, "dbrown")
    for x in (-1.95, 0, 1.95):
        k.box(x, 0.07, 0, 0.12, 0.12, 2.0, "dbrown")
