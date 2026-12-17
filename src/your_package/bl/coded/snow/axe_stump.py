from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("axe_stump", "prop", (1.0, 0.9, 0.75))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.4, 0.5, "dbrown", seg=8, r2=0.36)
    k.cyl(0, 0, 0.5, 0.33, 0.04, "plank", seg=8)
    k.extrude(
        [(0.0, 0.0), (0.09, 0.0), (0.55, 0.6), (0.46, 0.6)], "xz", -0.04, 0.04, "log", at=(0.0, 0.0)
    )
    k.box(0.52, 0.0, 0.52, 0.22, 0.06, 0.22, "slate")
    k.box(-0.2, 0.0, 0.54, 0.34, 0.3, 0.08, "snow", top=(0.2, 0.2))
    k.box(0.3, -0.35, 0, 0.7, 0.4, 0.14, "snow")
