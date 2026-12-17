from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("utility_box", "prop", (1.3, 0.55, 1.1), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.3, 0.55, 0.1, "graphite")
    k.box(0, 0, 0.1, 1.2, 0.5, 1.0, "gray", bevel=0.03)
    k.box(0, -0.255, 0.1, 0.03, 0.02, 1.0, "graphite")
    for sx in (-1, 1):
        for i in range(5):
            k.box(sx * 0.3, -0.255, 0.25 + 0.1 * i, 0.4, 0.02, 0.04, "graphite")
        k.box(sx * 0.55, -0.26, 0.85, 0.06, 0.03, 0.12, "steel")
    k.box(0, -0.26, 0.8, 0.22, 0.02, 0.16, "yellow")
