from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rope_ladder", "prop", (0.95, 0.12, 3.0))


def build(k: Kit) -> None:
    for s in (-1, 1):
        k.box(s * 0.28, 0, 0, 0.05, 0.05, 3.0, "rope")
    for i in range(9):
        k.cyl(0, 0, 0.2 + i * 0.3 + 0.035, 0.035, 0.6, "log", seg=6, axis="x")
    k.box(0, 0, 2.9, 0.7, 0.12, 0.1, "log")
    k.box(0, 0, 0.0, 0.7, 0.08, 0.06, "vine")
