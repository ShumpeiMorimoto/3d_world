from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("mailbox", "prop", (0.6, 0.6, 1.4))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.16, 0.16, 1.1, "log")
    k.box(0, 0, 0, 0.5, 0.5, 0.14, "stone")
    k.box(0, 0, 1.1, 0.34, 0.5, 0.26, "red", top=(0.28, 0.46))
    k.box(0, 0, 1.36, 0.3, 0.5, 0.08, "snow")
    k.box(0.2, 0.0, 1.15, 0.04, 0.04, 0.3, "yellow")
    k.box(0.22, 0.0, 1.38, 0.1, 0.18, 0.08, "yellow")
