from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("antenna", "prop", (1.6, 0.6, 8.3))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.3, 0.4, "graphite", seg=8)
    k.cyl(0, 0, 0.4, 0.12, 7.4, "steel", seg=8, r2=0.07)
    k.cyl(0, 0, 5.0, 0.75, 0.3, "silver", seg=12, r2=0.2, axis="y")
    k.box(0, 0, 6.6, 1.6, 0.1, 0.1, "steel")
    k.box(0, 0, 7.4, 1.1, 0.1, 0.1, "steel")
    k.box(0, 0, 7.8, 0.3, 0.3, 0.1, "graphite")
    k.blob(0, 0, 8.15, 0.15, 0.15, 0.15, "magenta")
