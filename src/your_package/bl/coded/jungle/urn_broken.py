from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("urn_broken", "prop", (1.2, 0.88, 0.5))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.25, 0.1, "brown", seg=10)
    k.cyl(0, 0, 0.1, 0.3, 0.35, "clay", seg=10, r2=0.45)
    k.cyl(0, 0, 0.35, 0.45, 0.06, "ochre", seg=10, r2=0.44)
    k.extrude([(-0.3, 0.0), (0.2, 0.0), (0.0, 0.2)], "xy", 0.45, 0.5, "clay", rz=0.4)
    k.extrude([(0.3, -0.4), (0.7, -0.3), (0.45, -0.1)], "xy", 0.0, 0.05, "clay", at=(0.0, 0.1))
    k.extrude([(-0.5, 0.2), (-0.2, 0.4), (-0.6, 0.45)], "xy", 0.0, 0.05, "brown", at=(0.1, 0.0))
    k.box(0.35, 0.3, 0, 0.12, 0.12, 0.08, "red")
    k.extrude([(-0.1, 0.0), (0.2, 0.0), (0.05, 0.28)], "xz", -0.03, 0.03, "clay", at=(0.2, 0.3))
