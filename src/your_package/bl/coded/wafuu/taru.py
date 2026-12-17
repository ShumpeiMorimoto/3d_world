from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("taru", "prop", (0.84, 0.84, 0.81), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.36, 0.4, "tan", seg=12, r2=0.42)
    k.cyl(0, 0, 0.4, 0.42, 0.4, "tan", seg=12, r2=0.36)
    for z in (0.12, 0.58):
        k.cyl(0, 0, z, 0.425, 0.07, "char", seg=12)
    k.cyl(0, 0, 0.78, 0.34, 0.03, "brown", seg=12)
