from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bench", "prop", (1.7, 0.6, 0.9))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 0.7, 0, 0, 0.1, 0.5, 0.45, "log")
        k.box(sx * 0.7, 0.22, 0.45, 0.1, 0.08, 0.45, "log")
    k.box(0, 0, 0.45, 1.7, 0.5, 0.08, "plank")
    k.box(0, 0.22, 0.65, 1.6, 0.06, 0.3, "plank")
    k.box(0, 0, 0.53, 1.4, 0.34, 0.07, "snow")
    k.box(0, 0.22, 0.95, 1.5, 0.1, 0.0 + 0.06, "snow")
