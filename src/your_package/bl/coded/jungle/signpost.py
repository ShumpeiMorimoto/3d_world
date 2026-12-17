from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("signpost", "prop", (1.0, 0.3, 2.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.07, 2.0, "log", seg=6)
    k.box(0.0, -0.1, 1.6, 0.9, 0.04, 0.3, "plank")
    k.box(-0.3, -0.13, 1.64, 0.2, 0.02, 0.22, "red")
    k.box(0.1, -0.13, 1.4, 0.7, 0.04, 0.2, "driftwood")
    k.box(0.0, 0.0, 0.0, 0.3, 0.3, 0.12, "ruin_warm")
    k.box(0.25, -0.1, 1.3, 0.03, 0.03, 0.3, "vine")
