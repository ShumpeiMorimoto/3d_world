from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("fence", "structure", (3.2, 0.3, 1.35))


def build(k: Kit) -> None:
    for i, x in enumerate((-1.5, 0.0, 1.5)):
        k.box(x, 0, 0, 0.16, 0.16, 1.2 + 0.04 * (i % 2), "log")
        k.box(x, 0, 1.2 + 0.04 * (i % 2), 0.22, 0.22, 0.12, "snow")
    for z in (0.4, 0.85):
        k.box(0, 0, z, 3.0, 0.08, 0.14, "dbrown")
    k.box(0, 0, 0.99, 2.9, 0.12, 0.08, "snow")
    k.box(-0.7, 0, 0.0, 0.6, 0.3, 0.14, "snow")
    k.box(1.0, 0, 0.0, 0.7, 0.3, 0.2, "snow")
