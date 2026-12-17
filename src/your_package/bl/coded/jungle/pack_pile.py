from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pack_pile", "prop", (1.79, 1.1, 0.78))


def build(k: Kit) -> None:
    k.box(-0.35, 0, 0, 0.6, 0.4, 0.7, "clay", bevel=0.04)
    k.box(-0.35, -0.2, 0.1, 0.5, 0.06, 0.3, "brown")
    k.box(-0.35, 0, 0.7, 0.4, 0.3, 0.08, "brown")
    k.cyl(0.3, 0.3, 0.17, 0.17, 0.7, "sail", seg=8, axis="x")
    k.cyl(0.3, 0.3, 0.17, 0.18, 0.06, "rope", seg=8, axis="x")
    k.cyl(0.3, -0.25, 0.04, 0.03, 0.9, "log", seg=6, axis="x", rz=0.4)
    k.box(0.65, -0.4, 0.0, 0.3, 0.12, 0.08, "steel")
    k.cyl(0.0, -0.45, 0.04, 0.03, 0.8, "log", seg=6, axis="x", rz=-0.2)
