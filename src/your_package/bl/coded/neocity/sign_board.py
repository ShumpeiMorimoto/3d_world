from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("sign_board", "prop", (1.6, 0.4, 3.2))


def build(k: Kit) -> None:
    k.box(-0.6, 0, 0, 0.4, 0.4, 0.1, "graphite")
    k.cyl(-0.6, 0, 0.1, 0.08, 3.1, "graphite", seg=8)
    k.box(-0.15, 0, 2.9, 0.9, 0.08, 0.08, "steel")
    k.box(0.3, 0, 2.0, 1.0, 0.12, 1.2, "pearl", bevel=0.03)
    k.box(0.3, -0.07, 2.8, 0.8, 0.03, 0.22, "orange")
    k.box(0.3, -0.07, 2.3, 0.8, 0.03, 0.22, "cyan")
