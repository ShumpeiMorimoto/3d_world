from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("lantern_post", "prop", (1.05, 0.75, 3.0))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.5, 0.5, 0.3, "stone")
    k.cyl(0, 0, 0.3, 0.1, 2.5, "log", seg=6, r2=0.07)
    k.box(0.3, 0, 2.5, 0.7, 0.07, 0.07, "log")
    k.box(0.58, 0, 2.0, 0.02, 0.02, 0.5, "char")
    k.box(0.58, 0, 1.6, 0.3, 0.3, 0.4, "yellow")
    k.cyl(0.58, 0, 2.0, 0.22, 0.14, "char", seg=6, r2=0.05)
    k.box(0.58, 0, 2.12, 0.3, 0.3, 0.07, "snow")
    k.box(0.58, 0, 1.55, 0.34, 0.34, 0.06, "char")
    k.box(0, 0, 2.95, 0.3, 0.3, 0.06, "snow")
    k.box(0.35, -0.3, 0, 0.6, 0.4, 0.18, "snow")
