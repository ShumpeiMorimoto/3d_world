from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("rope_coil", "prop", (1.2, 0.97, 0.5))


def build(k: Kit) -> None:
    for i, c in enumerate(("rope", "sand", "rope", "sand")):
        k.cyl(0, 0, 0.1 * i, 0.5 - 0.02 * i, 0.1, c, seg=12)
    k.cyl(0, 0, 0.4, 0.14, 0.1, "dbrown", seg=8)
    k.box(0.45, 0.2, 0.0, 0.5, 0.12, 0.1, "rope", rz=0.4)
