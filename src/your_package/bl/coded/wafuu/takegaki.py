from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("takegaki", "plant", (3.0, 0.2, 1.6))


def build(k: Kit) -> None:
    for i in range(14):
        k.cyl(-1.43 + i * 0.22, 0, 0, 0.055, 1.5 + (i % 3) * 0.05, "leaf", seg=6)
    for z in (0.4, 1.0):
        k.cyl(-1.5, 0.08, z, 0.04, 3.0, "tan", seg=6, axis="x")
