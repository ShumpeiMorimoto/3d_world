from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("guard_rail", "prop", (2.0, 0.12, 0.95), symmetric=True)


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.cyl(sx * 0.96, 0, 0, 0.04, 0.88, "pearl", seg=6)
        k.cyl(sx * 0.96, 0, 0.88, 0.05, 0.07, "steel", seg=6)
        k.box(sx * 0.96, -0.05, 0.3, 0.06, 0.03, 0.12, "red")
    k.cyl(-0.96, 0, 0.78, 0.035, 1.92, "pearl", seg=6, axis="x")
    k.cyl(-0.96, 0, 0.45, 0.035, 1.92, "pearl", seg=6, axis="x")
