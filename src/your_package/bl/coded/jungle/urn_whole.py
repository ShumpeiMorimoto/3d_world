from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("urn_whole", "prop", (0.9, 0.9, 1.1))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.25, 0.1, "brown", seg=10)
    k.cyl(0, 0, 0.1, 0.3, 0.35, "clay", seg=10, r2=0.45)
    k.cyl(0, 0, 0.45, 0.45, 0.25, "clay", seg=10, r2=0.3)
    k.cyl(0, 0, 0.6, 0.46, 0.1, "red", seg=10, r2=0.46)
    k.cyl(0, 0, 0.7, 0.3, 0.25, "clay", seg=10, r2=0.2)
    k.cyl(0, 0, 0.95, 0.25, 0.1, "brown", seg=10)
    k.cyl(0, 0, 0.35, 0.44, 0.06, "ochre", seg=10, r2=0.44)
