from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tobiishi", "prop", (2.86, 0.76, 0.12))


def build(k: Kit) -> None:
    for i, (x, y) in enumerate(((-1.2, 0.0), (-0.6, 0.2), (0.0, -0.1), (0.6, 0.2), (1.2, 0.0))):
        k.cyl(x, y, 0, 0.25, 0.12, "gray" if i % 2 else "lav", seg=8, r2=0.22)
